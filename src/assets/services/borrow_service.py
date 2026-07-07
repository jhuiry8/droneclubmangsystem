from django.utils import timezone
from datetime import timedelta
from core.models import User
from assets.models import Asset, BorrowRecord

class BorrowService:
    @staticmethod
    def request_borrow(user: User, asset_id: int, days_to_borrow: int = 7) -> BorrowRecord:
        """
        處理器材租借請求，並驗證租借次數限制。
        - 幹部 (OFFICER): 無限制
        - 已考試社員 (PASSED_MEMBER): 10次/月
        - 試聽/未考試社員 (TRIAL/MEMBER): 2次/月
        """
        # 1. 取得資產與檢查狀態
        try:
            asset = Asset.objects.get(id=asset_id)
        except Asset.DoesNotExist:
            raise ValueError("找不到指定的器材")
            
        if asset.status != 'AVAILABLE':
            raise ValueError(f"該器材目前不可借用 (狀態: {asset.get_status_display()})")
            
        # 2. 判斷是否被停權
        from core.services.warning_service import WarningService
        if WarningService.is_suspended(user):
            raise ValueError(f"您目前處於停權狀態 (至 {user.suspended_until.strftime('%Y-%m-%d')} 止)，無法借用器材")

        # 3. 判斷身分與限制
        # TRIAL 不得單獨借用進階設備 (章程規定)，此處預設全部器材皆受此限
        if user.membership_status == 'TRIAL':
            raise ValueError("非正式社員 (TRIAL) 不得單獨借用社團公用進階飛行設備，請繳交社費晉升。")

        if user.membership_status not in ['OFFICER', 'PREP_OFFICER']:
            # 依據是否通過安全考核決定次數
            limit = 10 if user.passed_exam else 2
            
            # 計算當月已經借了幾次 (包含所有狀態)
            now = timezone.now()
            start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            
            current_month_borrows = BorrowRecord.objects.filter(
                user=user,
                borrow_date__gte=start_of_month
            ).count()
            
            if current_month_borrows >= limit:
                raise ValueError(f"租借失敗：您當月的租借額度已滿 (上限 {limit} 次，已借 {current_month_borrows} 次)")
                
        # 3. 建立借用紀錄 (預設狀態 PENDING，等管理員審核或自動轉借出)
        # 此處先將資產狀態標記為 IN_USE，並產生紀錄
        asset.status = 'IN_USE'
        asset.save()
        
        expected_return = timezone.now() + timedelta(days=days_to_borrow)
        record = BorrowRecord.objects.create(
            asset=asset,
            user=user,
            expected_return_date=expected_return,
            status='BORROWED' # 或者 'PENDING' 取決於後續審核機制
        )
        
        return record

from django.utils import timezone
from dateutil.relativedelta import relativedelta
from core.models import User, WarningRecord

class WarningService:
    @staticmethod
    def issue_warning(target_user: User, reason: str, issued_by: User = None) -> WarningRecord:
        """
        對目標使用者發出警告。
        如果警告次數達到 3 次，自動將使用者停權 2 個月，並將警告次數歸零重新計算。
        """
        # Create warning record
        record = WarningRecord.objects.create(
            user=target_user,
            reason=reason,
            issued_by=issued_by
        )
        
        # Increment warning count
        target_user.warning_count += 1
        
        # Check suspension condition
        if target_user.warning_count >= 3:
            # Suspend for 2 months
            now = timezone.now()
            suspend_until = now + relativedelta(months=2)
            
            target_user.suspended_until = suspend_until
            # Reset warning count after suspension
            target_user.warning_count = 0
            
        target_user.save()
        return record
    
    @staticmethod
    def is_suspended(user: User) -> bool:
        """
        檢查使用者是否在停權狀態。
        """
        if user.suspended_until and user.suspended_until > timezone.now():
            return True
        return False

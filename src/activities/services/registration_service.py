from django.contrib.auth import get_user_model
from core.models import User
from activities.models import Activity, Registration
import uuid

class RegistrationService:
    @staticmethod
    def register_for_activity(activity_id: int, student_id: str, name: str) -> Registration:
        """
        處理活動報名。若學號不存在，自動建立為「試聽 (TRIAL)」身分的使用者。
        """
        User = get_user_model()
        
        # 1. Check if user exists by student_id
        if not student_id:
            raise ValueError("學號不得為空")
        try:
            user = User.objects.get(student_id=student_id)
        except User.DoesNotExist:
            # 2. Auto-create user as TRIAL if not exists
            # username is required in AbstractUser, so we generate a safe one
            safe_username = f"trial_{student_id}_{uuid.uuid4().hex[:6]}"
            user = User.objects.create(
                username=safe_username,
                student_id=student_id,
                first_name=name, # store name in first_name
                membership_status='TRIAL'
            )
            
        # 3. 檢查是否被停權
        from core.services.warning_service import WarningService
        if WarningService.is_suspended(user):
            raise ValueError(f"您目前處於停權狀態 (至 {user.suspended_until.strftime('%Y-%m-%d')} 止)，無法報名活動")

        # 4. 檢查 TRIAL 身分上課次數限制 (最多 2 次)
        if user.membership_status == 'TRIAL':
            past_registrations = Registration.objects.filter(user=user).count()
            if past_registrations >= 2:
                raise ValueError("非正式社員最多僅能參與 2 次社課。若欲繼續參與，請繳交社費晉升為正式社員。")
            
        # 3. Check activity existence
        try:
            activity = Activity.objects.get(id=activity_id)
        except Activity.DoesNotExist:
            raise ValueError("指定的活動不存在")
            
        # 4. Check capacity (if > 0)
        if activity.capacity > 0:
            current_count = Registration.objects.filter(activity=activity).count()
            if current_count >= activity.capacity:
                raise ValueError("活動名額已滿")
                
        # 5. Create registration
        # use get_or_create to prevent duplicate registrations
        registration, created = Registration.objects.get_or_create(
            activity=activity,
            user=user
        )
        
        if not created:
            raise ValueError("該學號已經報名過此活動")
            
        return registration

from django.db import models
from django.contrib.auth.models import AbstractUser

class Role(models.Model):
    # Defining a basic Role model for RBAC
    name = models.CharField(max_length=50, unique=True, verbose_name="角色名稱")
    description = models.TextField(blank=True, verbose_name="角色描述")
    permissions = models.JSONField(default=dict, verbose_name="權限設定", help_text="以 JSON 格式儲存角色的各項權限")

    class Meta:
        verbose_name = "角色"
        verbose_name_plural = "角色"

    def __str__(self):
        return self.name

class User(AbstractUser):
    MEMBERSHIP_CHOICES = [
        ('TRIAL', '非正式社員/體驗學員'),
        ('MEMBER', '正式社員'),
        ('PREP_OFFICER', '籌備幹部'),
        ('OFFICER', '幹部'),
    ]

    FEE_CHOICES = [
        ('UNPAID', '未繳費'),
        ('SEMESTER_PAID', '已繳單學期 ($500)'),
        ('LIFETIME_PAID', '已繳終身制 ($1000)'),
    ]

    # Custom User model replacing the default Django user
    # Linking to Role model for dynamic permissions
    roles = models.ManyToManyField('Role', related_name='users', blank=True, verbose_name="所屬角色")
    phone = models.CharField(max_length=20, blank=True, verbose_name="聯絡電話")
    student_id = models.CharField(max_length=20, blank=True, unique=True, null=True, verbose_name="學號")
    membership_status = models.CharField(max_length=20, choices=MEMBERSHIP_CHOICES, default='TRIAL', verbose_name="社團身分")
    
    fee_status = models.CharField(max_length=20, choices=FEE_CHOICES, default='UNPAID', verbose_name="社費繳交狀態")
    passed_exam = models.BooleanField(default=False, verbose_name="是否通過安全考核")
    
    warning_count = models.IntegerField(default=0, verbose_name="警告次數")
    suspended_until = models.DateTimeField(null=True, blank=True, verbose_name="停權到期日")

    class Meta:
        verbose_name = "使用者"
        verbose_name_plural = "使用者"

    def __str__(self):
        return f"{self.username} ({self.get_full_name() or self.student_id})"

class ContributionRecord(models.Model):
    STATUS_CHOICES = [
        ('PENDING', '待審核'),
        ('APPROVED', '已核准'),
        ('REJECTED', '退回'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contributions', verbose_name="幹部/使用者")
    event_name = models.CharField(max_length=100, verbose_name="貢獻事項")
    description = models.TextField(blank=True, verbose_name="貢獻細節")
    points = models.DecimalField(max_digits=5, decimal_places=1, default=0.0, verbose_name="貢獻值")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name="狀態")
    date = models.DateField(verbose_name="發生日期")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="建立時間")

    class Meta:
        verbose_name = "貢獻值紀錄"
        verbose_name_plural = "貢獻值紀錄"
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.event_name} ({self.points}點)"

class WarningRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='warnings', verbose_name="被警告人")
    reason = models.TextField(verbose_name="警告事由")
    issued_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='issued_warnings', verbose_name="開罰人")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="警告時間")

    class Meta:
        verbose_name = "警告紀錄"
        verbose_name_plural = "警告紀錄"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} 警告紀錄 ({self.created_at.strftime('%Y-%m-%d')})"

class FeeRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fee_records', verbose_name="繳費人")
    amount = models.IntegerField(verbose_name="繳費金額")
    fee_type = models.CharField(max_length=20, choices=User.FEE_CHOICES, verbose_name="繳費類型")
    shirt_issued = models.BooleanField(default=False, verbose_name="是否已發放社服")
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='recorded_fees', verbose_name="經手人(總務)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="繳費時間")

    class Meta:
        verbose_name = "社費繳交紀錄"
        verbose_name_plural = "社費繳交紀錄"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.get_fee_type_display()} (${self.amount})"

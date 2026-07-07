from django.db import models
from django.conf import settings

class Activity(models.Model):
    title = models.CharField(max_length=200, verbose_name="活動名稱")
    description = models.TextField(blank=True, verbose_name="活動說明")
    date = models.DateTimeField(verbose_name="活動日期")
    capacity = models.IntegerField(default=0, verbose_name="人數限制 (0表示無限制)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="建立時間")

    class Meta:
        verbose_name = "活動"
        verbose_name_plural = "活動"
        ordering = ['-date']

    def __str__(self):
        return self.title

class Registration(models.Model):
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name='registrations', verbose_name="報名活動")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activity_registrations', verbose_name="報名者")
    registered_at = models.DateTimeField(auto_now_add=True, verbose_name="報名時間")
    attended = models.BooleanField(default=False, verbose_name="是否出席")

    class Meta:
        verbose_name = "活動報名紀錄"
        verbose_name_plural = "活動報名紀錄"
        unique_together = ('activity', 'user') # 一人只能報名一次

    def __str__(self):
        return f"{self.user} -> {self.activity.title}"

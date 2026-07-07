from django.db import models
from django.conf import settings

class Regulation(models.Model):
    title = models.CharField(max_length=200, verbose_name="法規標題")
    content = models.TextField(verbose_name="法規內容", help_text="支援純文字或 Markdown 格式")
    version = models.CharField(max_length=20, default="v1.0", verbose_name="版本號")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="建立時間")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="最後修改時間")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, verbose_name="建立者")

    class Meta:
        verbose_name = "社團規章"
        verbose_name_plural = "社團規章"
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.title} ({self.version})"

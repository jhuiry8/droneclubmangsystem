from django.db import models
from django.conf import settings

class OfficialDocument(models.Model):
    document_number = models.CharField(max_length=50, blank=True, verbose_name="發文字號")
    document_type = models.CharField(max_length=50, verbose_name="公文類型", default="函")
    subject = models.CharField(max_length=255, verbose_name="主旨")
    # descriptions stored as JSON array of strings
    descriptions = models.JSONField(default=list, verbose_name="說明")
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, verbose_name="建立者")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="建立時間")

    class Meta:
        verbose_name = "公文紀錄"
        verbose_name_plural = "公文紀錄"

    def __str__(self):
        return f"{self.document_number or '未編號'} - {self.subject}"

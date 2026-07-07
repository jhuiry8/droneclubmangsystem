from django.db import models
from django.conf import settings

class Asset(models.Model):
    STATUS_CHOICES = [
        ('AVAILABLE', '可借用'),
        ('IN_USE', '借用中'),
        ('MAINTENANCE', '維修中'),
        ('SCRAPPED', '報廢'),
    ]

    name = models.CharField(max_length=100, verbose_name="資產名稱")
    serial_number = models.CharField(max_length=50, unique=True, verbose_name="資產編號")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE', verbose_name="狀態")
    purchase_date = models.DateField(null=True, blank=True, verbose_name="購買日期")
    notes = models.TextField(blank=True, verbose_name="備註")

    class Meta:
        verbose_name = "社團資產"
        verbose_name_plural = "社團資產"

    def __str__(self):
        return f"{self.serial_number} - {self.name} ({self.get_status_display()})"


class ScrapRecord(models.Model):
    asset = models.OneToOneField(Asset, on_delete=models.CASCADE, related_name='scrap_record', verbose_name="關聯資產")
    reason = models.TextField(verbose_name="報廢原因")
    scrap_date = models.DateTimeField(auto_now_add=True, verbose_name="報廢時間")
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, verbose_name="通報人")

    class Meta:
        verbose_name = "報廢紀錄"
        verbose_name_plural = "報廢紀錄"

    def __str__(self):
        return f"{self.asset.name} 報廢紀錄 ({self.scrap_date.strftime('%Y-%m-%d')})"

class BorrowRecord(models.Model):
    STATUS_CHOICES = [
        ('PENDING', '待審核'),
        ('BORROWED', '租借中'),
        ('RETURNED', '已歸還'),
        ('OVERDUE', '逾期未還'),
    ]

    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='borrow_records', verbose_name="租借資產")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='borrow_records', verbose_name="借用人")
    borrow_date = models.DateTimeField(auto_now_add=True, verbose_name="借出時間")
    expected_return_date = models.DateTimeField(verbose_name="預計歸還時間")
    actual_return_date = models.DateTimeField(null=True, blank=True, verbose_name="實際歸還時間")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name="狀態")

    class Meta:
        verbose_name = "租借紀錄"
        verbose_name_plural = "租借紀錄"
        ordering = ['-borrow_date']

    def __str__(self):
        return f"{self.user} 借用 {self.asset.name} ({self.get_status_display()})"

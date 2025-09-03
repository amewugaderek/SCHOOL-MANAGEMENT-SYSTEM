from django.db import models


class PaymentFeature(models.Model):
    """Feature model for payment system."""
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "payment_feature"
        verbose_name = "Payment Feature"
        verbose_name_plural = "Payment Features"

    def __str__(self):
        return self.name
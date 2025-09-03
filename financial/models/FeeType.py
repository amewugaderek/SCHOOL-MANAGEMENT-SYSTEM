from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _

class FeeType(models.Model):
    """
    Model representing a type of fee.
    """
    name = models.CharField(max_length=100, unique=True, help_text=_("Name of the fee type (e.g., Tuition)."))
    description = models.TextField(max_length=500,null=True, blank=True, help_text=_("Optional description."))
    is_recurring = models.BooleanField(default=False, help_text=_("Is this fee recurring?"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        db_table = 'fee_types'
        verbose_name = "Fee Type"
        verbose_name_plural = "Fee Types"
        ordering = ['name']

    def __str__(self):
        return self.name

    def clean(self):
        self.name = self.name.strip().title()
        if not self.name:
            raise ValidationError(_("Fee type name cannot be empty."))

    def __repr__(self):
        return f"FeeType(id={self.id}, name={self.name}, describe={self.describe}, is_recurring={self.is_recurring}, is_active={self.is_active})"




# class Payment(models.Model):
#     student = models.ForeignKey('Student', on_delete=models.CASCADE, related_name='payments')
#     amount = models.DecimalField(max_digits=10, decimal_places=2)
#     payment_date = models.DateTimeField(default=timezone.now)
#     payment_method = models.CharField(max_length=50, choices=[
#         ('cash', 'Cash'),
#         ('bank', 'Bank Transfer'),
#         ('mobile', 'Mobile Payment'),
#     ], default='cash')
#     receipt_number = models.CharField(max_length=50, blank=True)
#
#     class Meta:
#         db_table = 'payments'
#         ordering = ['-payment_date']
#         verbose_name = 'Payment'
#         verbose_name_plural = 'Payments'
#
#     def __str__(self):
#         return f"{self.student.get_full_name} - {self.amount} - {self.payment_date}"
from django.db import models

from authentication.models import User
from .paymentFeature import PaymentFeature

from django.db import models
from django.core.validators import MinValueValidator
import uuid

class Payment(models.Model):
    """
    Represents a payment made for a specific payment feature within an academic term.
    """
    PAYMENT_METHODS = (
        ('CASH', 'Cash'),
        ('CHECK', 'Check'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('CARD', 'Credit/Debit Card'),
        ('ONLINE', 'Online Payment'),
    )

    PAYMENT_STATUS = (
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('REFUNDED', 'Refunded'),
    )

    payment_feature = models.ForeignKey(
        'PaymentFeature',
        on_delete=models.CASCADE,
        related_name='payments',
        help_text="The payment feature associated with this payment."
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text="The payment amount."
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        help_text="The method used for the payment."
    )
    # academic_term = models.ForeignKey(
    #     'AcademicTerm',
    #     on_delete=models.PROTECT,
    #     help_text="The academic term during which the payment was made."
    # )
    transaction_date = models.DateTimeField(
        auto_now_add=True,
        help_text="The date and time when the payment was recorded."
    )
    reference_number = models.CharField(
        max_length=36,
        unique=True,
        default=uuid.uuid4,
        editable=False,
        help_text="A unique identifier for the payment."
    )

    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='PENDING',
        help_text="The current status of the payment."
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes or comments about the payment."
    )
    received_by = models.ForeignKey(User, on_delete=models.PROTECT, null=True)

    class Meta:
        db_table= 'payment_record'
        ordering = ['-transaction_date']
        # indexes = [
        #     models.Index(fields=['reference_number']),
        #     models.Index(fields=['payment_feature', 'academic_term']),
        # ]
        # constraints = [
        #     models.CheckConstraint(
        #         check=models.Q(amount__gte=0.01),
        #         name='payment_amount_positive'
        #     )
        # ]

    def __str__(self):
        return f"Payment #{self.reference_number} - {self.payment_feature.name} - {self.amount}"

    def save(self, *args, **kwargs):
        """Override save to ensure reference number is set if not provided."""
        if not self.reference_number:
            self.reference_number = str(uuid.uuid4())
        super().save(*args, **kwargs)


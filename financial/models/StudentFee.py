from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.forms import model_to_dict

from account.models import Student
from financial.models.FeeStructure import FeeStructure
from django.utils.translation import gettext_lazy as _

from payments.models.payment import Payment
from school.models import AcademicTerm


class StudentFee(models.Model):
    """
    Model representing a student's fee payment.
    """
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fees')
    fee_structure = models.ManyToManyField(FeeStructure, related_name='student_fees')
    academic_term = models.ForeignKey(AcademicTerm, on_delete=models.PROTECT, null=True, blank=True)
    payment = models.ManyToManyField(Payment, related_name='student_fees', blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('PENDING', 'Pending'),
            ('PARTIAL', 'Partial'),
            ('PAID', 'Paid'),
        ],
        default='PENDING',
        help_text=_("Payment status.")
    )


    class Meta:
        verbose_name = "Student Fee"
        verbose_name_plural = "Student Fees"

    def __str__(self):
        return f"{self.student} - {self.fee_structure}"

    @property
    def amount_paid(self):
        return self.payment.aggregate(total=Sum('amount'))['total'] or 0.00

    @property
    def amount_due(self):
        return self.fee_structure.aggregate(total=Sum('amount'))['total'] or 0.00

    @property
    def balance(self):
        """Calculate remaining balance"""
        return self.amount_due - self.amount_paid

    def update_status(self):
        """Update payment status based on payments"""
        if self.amount_paid >= self.amount_due:
            self.status = 'PAID'
        elif self.amount_paid > 0:
            self.status = 'PARTIAL'
        else:
            self.status = 'PENDING'

        # # Check for overdue status
        # if self.due_date and self.due_date < timezone.now().date():
        #     if self.status != 'PAID':
        #         self.status = 'OVERDUE'

        self.save()

    def clean(self):
        if self.amount_paid < 0:
            raise ValidationError(_("Amount paid cannot be negative."))


    def to_json(self):
        """
        Convert the StudentFee instance to JSON format.
        """
        item = model_to_dict(self)
        item['id'] = self.id
        item['amount_due'] = self.amount_due
        item['amount_paid'] = self.amount_paid
        item['student'] = self.student.get_full_name()
        return item


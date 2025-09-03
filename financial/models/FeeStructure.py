from django.db import models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _
from financial.models import FeeType
from school.models import GradeClass, AcademicYear, AcademicTerm


class FeeStructure(models.Model):
    """
    Model representing the structure of a fee.
    """
    fee_type = models.ForeignKey(FeeType, on_delete=models.PROTECT, related_name='fee_structures')
    grade_level = models.ManyToManyField(
        GradeClass,
        related_name='fee_structures',

        help_text=_("Optional grade level for this fee.")
    )
    academic_term = models.ForeignKey(
        AcademicTerm,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        help_text=_("Optional term for term-specific fees.")
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, help_text=_("Fee amount."))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Fee Structure"
        verbose_name_plural = "Fee Structures"
        unique_together = ['fee_type', 'academic_term']
        ordering = ['fee_type__name', 'academic_term__name']

    def __str__(self):
        return f"{self.fee_type} ({self.academic_term})"

    def total_fee_for_grade(self, grade):
        """
        Returns the total fee for a specific grade level across all fee structures
        that match the same academic term and are active.
        """
        return FeeStructure.objects.filter(
            grade_level=grade,
            academic_term=self.academic_term,
            is_active=True
        ).aggregate(total=Sum('amount'))['total'] or 0

    # def clean(self):
    #     if self.academic_term and self.academic_term.academic_year != self.academic_year:
    #         raise ValidationError(_("Academic term must belong to the selected academic year."))
    #     if self.amount < 0:
    #         raise ValidationError(_("Amount cannot be negative."))

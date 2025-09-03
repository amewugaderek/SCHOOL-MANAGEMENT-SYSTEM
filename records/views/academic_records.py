from django.views.generic import ListView
from records.models.academicRecord import AcademicRecord

class AcademicRecordsView(ListView):
    """View for displaying academic records."""
    model = AcademicRecord
    template_name = 'records/academic.html'
    context_object_name = 'academic_records'

    # filterset_class = GradeClassFilter

    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        context = super().get_context_data(**kwargs)
        # context['form'] = GradeClassForm()
        return context
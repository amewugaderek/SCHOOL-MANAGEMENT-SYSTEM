# views.py
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import UpdateView
from django.urls import reverse_lazy

from school.models import AcademicYear, AcademicTerm
from school.models.SystemConfiguration import SystemConfiguration


class SystemConfigView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = SystemConfiguration
    fields = []  # We'll handle fields manually
    template_name = 'config/system_config.html'
    success_url = reverse_lazy('system-config')

    def test_func(self):
        return self.request.user.is_superuser

    def get_object(self):
        return SystemConfiguration.get_solo()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_sessions'] = AcademicYear.objects.filter(is_active=True)
        context['sessions'] = AcademicYear.objects.all().order_by('-start_date')
        context['terms'] = AcademicTerm.objects.all().order_by('-start_date')
        return context

    def post(self, request, *args, **kwargs):
        config = self.get_object()
        session_id = request.POST.get('current_session')
        term_id = request.POST.get('current_term')

        try:
            if session_id:
                session = AcademicYear.objects.get(pk=session_id)
                config.current_session = session
                messages.success(request, f"Current session set to {session.name}")

            if term_id:
                term = AcademicTerm.objects.get(pk=term_id)
                if session_id and term.session != config.current_session:
                    messages.error(request, "Selected term doesn't belong to the current session")
                else:
                    config.current_term = term
                    messages.success(request, f"Current term set to {term.name}")

            config.save()
        except Exception as e:
            messages.error(request, f"Error updating configuration: {str(e)}")

        return super().post(request, *args, **kwargs)
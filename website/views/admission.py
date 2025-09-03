from django.views.generic import TemplateView


class AdmissionInformation(TemplateView):
    template_name = "admission/information.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['admission'] = True
        return context

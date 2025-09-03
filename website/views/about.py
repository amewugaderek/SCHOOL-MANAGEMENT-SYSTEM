from django.views.generic import TemplateView


class AboutInformation(TemplateView):
    template_name = "website/about.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['about'] = True
        return context
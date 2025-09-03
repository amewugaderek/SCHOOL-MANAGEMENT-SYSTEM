from django.contrib import messages
from django.views.generic import TemplateView

from config.utils import logger
from school.models import SchoolInformation


class SchoolInfoTemplateView(TemplateView):
    template_name = "system/school/details.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        try:
            # Fetch the single school (use first() instead of id=1 for flexibility)
            school = SchoolInformation.objects.first()
            if not school:
                logger.warning("No SchoolInformation instance found.")
                messages.error(self.request, "No school information available.", extra_tags="danger")
                context["school"] = None
                context["config"] = None
                context["academic_terms"] = []
                return context

            context["school"] = school
            # Fetch SchoolConfig
            config = getattr(school, 'config', None)
            context["config"] = config
            # Fetch academic terms for the current session
            if config and config.current_session:
                context["academic_terms"] = config.current_session.terms.all()
            else:
                context["academic_terms"] = []
            logger.info(f"Successfully loaded school information for {school.name}")
        except Exception as e:
            logger.error(f"Error loading school information: {str(e)}", exc_info=True)
            messages.error(self.request, "An error occurred while loading school information.", extra_tags="danger")
            context["school"] = None
            context["config"] = None
            context["academic_terms"] = []

        return context

    def get(self, request, *args, **kwargs):
        context = self.get_context_data(**kwargs)
        if not context["school"]:
            # Redirect or render with error message
            return self.render_to_response(context)
        return super().get(request, *args, **kwargs)
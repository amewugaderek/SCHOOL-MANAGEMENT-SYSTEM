from django.contrib import messages
from django.db import transaction, IntegrityError
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView

from config.utils import logger
from payments.forms.paymentFeature import PaymentFeatureForm
from payments.models import PaymentFeature
from school.forms.subject import SubjectForm


class PaymentFeatureView(ListView):
    model = PaymentFeature
    template_name = 'payment/feature/feature.html'
    context_object_name = 'payment_features'  # Fixed to match model name
    paginate_by = 10
    redirect_url = reverse_lazy('payments:payment-feature')

    def get_context_data(self, **kwargs):
        """Add custom form and additional context data to the view."""
        context = super().get_context_data(**kwargs)
        context['active_tab'] = ['payment', 'feature']
        edit_id = self.request.GET.get('edit')
        if edit_id:
            logger.info(f"User {self.request.user.username} editing payment feature with ID: {edit_id}")
            try:
                instance = get_object_or_404(PaymentFeature, id=edit_id)
                context['form'] = PaymentFeatureForm(instance=instance)
                context['is_editing'] = True
                context['edit_payment_feature'] = instance
            except Http404:
                logger.warning(f"Invalid payment feature ID {edit_id} provided for editing by user {self.request.user.username}")
                messages.error(self.request, "Invalid payment feature ID provided for editing.")
                context['form'] = PaymentFeatureForm()
                context['is_editing'] = False
        else:
            logger.info(f"User {self.request.user.username} rendering empty form for creating new payment feature")
            context['form'] = PaymentFeatureForm()
            context['is_editing'] = False
        return context

    def post(self, request, *args, **kwargs):
        """Handle form submission for creating, updating, or deleting a payment feature."""
        logger.info(f"Processing POST request for payment feature by user {request.user.username}")
        if request.POST.get('action') == 'delete':
            payment_feature_id = request.POST.get('payment_feature_id')
            logger.info(f"Delete action triggered for payment feature ID: {payment_feature_id} by user {request.user.username}")
            try:
                payment_feature = get_object_or_404(PaymentFeature, id=payment_feature_id)
                payment_feature.delete()
                logger.info(f"Payment feature '{payment_feature.name}' deleted successfully by user {request.user.username}")
                messages.success(request, f"Payment feature '{payment_feature.name}' deleted successfully.", extra_tags="success")
            except Http404:
                logger.warning(f"Invalid payment feature ID {payment_feature_id} provided by user {request.user.username}")
                messages.error(request, "Invalid payment feature ID provided.")
            except Exception as e:
                logger.error(f"Error deleting payment feature ID {payment_feature_id}: {str(e)}", exc_info=True)
                messages.error(request, "An unexpected error occurred while deleting the payment feature.")
            return redirect(self.redirect_url)

        # Handle form submission for creating or updating a payment feature
        edit_id = request.POST.get('edit_id')
        instance = None
        action = "created"
        if edit_id:
            logger.info(f"Update action triggered for payment feature ID: {edit_id} by user {request.user.username}")
            try:
                instance = get_object_or_404(PaymentFeature, id=edit_id)
                action = "updated"
            except Http404:
                logger.warning(f"Invalid payment feature ID {edit_id} provided by user {request.user.username}")
                messages.error(request, "Invalid payment feature ID provided.")
                return redirect(self.redirect_url)

        form = PaymentFeatureForm(request.POST, instance=instance)
        if form.is_valid():
            try:
                with transaction.atomic():
                    payment_feature = form.save()
                    logger.info(f"Payment feature '{payment_feature.name}' {action} successfully by user {request.user.username}")
                    messages.success(request, f"Payment feature '{payment_feature.name}' {action} successfully.", extra_tags="success")
                    return redirect(self.redirect_url)
            except IntegrityError as e:
                logger.error(f"Database error while {action} payment feature: {str(e)}", exc_info=True)
                messages.error(request, f"A database error occurred while {action} the payment feature.", extra_tags="danger")
                return redirect(self.redirect_url)
            except Exception as e:
                logger.error(f"Unexpected error while {action} payment feature: {str(e)}", exc_info=True)
                messages.error(request, f"An unexpected error occurred while {action} the payment feature.", extra_tags="danger")
                return redirect(self.redirect_url)
        else:
            logger.warning(f"Form validation failed while trying to {action} a payment feature by user {request.user.username}. Errors: {form.errors.as_text()}")
            messages.error(request, f"Error {action} payment feature. Please correct the errors below.", extra_tags="danger")
            self.object_list = self.get_queryset()
            context = self.get_context_data(form=form)
            if edit_id and instance:
                context['is_editing'] = True
                context['edit_payment_feature'] = instance
            return self.render_to_response(context)

    def get(self, request, *args, **kwargs):
        """Override GET to log access and handle errors."""
        logger.info(f"User {request.user.username} accessed PaymentFeatureView")
        try:
            return super().get(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Error rendering payment feature list for user {request.user.username}: {str(e)}", exc_info=True)
            messages.error(request, "An error occurred while loading the payment feature list.", extra_tags="danger")
            return redirect(self.redirect_url)
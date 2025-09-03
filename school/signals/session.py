from django.db.models.signals import post_save
from django.dispatch import receiver

from school.models import AcademicSession, AcademicTerm
from school.models.SystemConfiguration import SystemConfiguration


@receiver(post_save, sender=AcademicSession)
def update_session_config(sender, instance, **kwargs):
    """Automatically update system config when a session is activated"""
    if instance.is_active:
        config = SystemConfiguration.get_solo()
        if config.current_session != instance:
            config.current_session = instance
            config.save()

@receiver(post_save, sender=AcademicTerm)
def update_term_config(sender, instance, **kwargs):
    """Automatically update system config when a term is activated"""
    if instance.is_active:
        config = SystemConfiguration.get_solo()
        if config.current_term != instance:
            config.current_term = instance
            config.save()
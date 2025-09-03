import logging
from django.db import models, transaction
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from django.core.cache import cache
from django.utils import timezone

logger = logging.getLogger(__name__)

class SystemConfiguration(models.Model):
    current_session = models.ForeignKey(
        'AcademicYear',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_session_config',
        verbose_name="Current Academic Year",
        help_text=_("Current academic year for the system.")
    )
    current_term = models.ForeignKey(
        'AcademicTerm',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_term_config',
        verbose_name="Current Academic Term",
        help_text=_("Current academic term for the system.")
    )
    last_updated = models.DateTimeField(auto_now=True, verbose_name="Last Updated")
    is_active = models.BooleanField(
        default=True,
        help_text=_("Marks the active configuration instance (enforces singleton).")
    )

    class Meta:
        db_table = 'system_configuration'
        verbose_name = "System Configuration"
        verbose_name_plural = "System Configuration"
        constraints = [
            models.UniqueConstraint(
                fields=['is_active'],
                condition=models.Q(is_active=True),
                name='unique_active_system_config'
            )
        ]

    def __str__(self):
        session = self.current_session.name if self.current_session else "None"
        term = self.current_term.name if self.current_term else "None"
        return f"System Config: Year={session}, Term={term} (Updated: {self.last_updated})"


    def save(self, *args, **kwargs):
        """Enforce singleton and validation."""
        with transaction.atomic():
            self.full_clean()
            # Deactivate other instances
            if self.is_active:
                SystemConfiguration.objects.filter(
                    is_active=True
                ).exclude(pk=self.pk).update(is_active=False)
            super().save(*args, **kwargs)
            # Update cache
            cache.set('system_configuration', self, timeout=3600)
            logger.info(f"Saved SystemConfiguration: session={self.current_session}, term={self.current_term}")

    @classmethod
    def get_or_create(cls):
        """Get or create the singleton instance."""
        try:
            with transaction.atomic():
                obj, created = cls.objects.select_for_update().get_or_create(
                    is_active=True,
                    defaults={}
                )
                if created:
                    logger.info("Created SystemConfiguration instance.")
                    # Auto-set session/term
                    obj.clean()
                    obj.save()
                return obj
        except Exception as e:
            logger.error(f"Error getting/creating SystemConfiguration: {str(e)}", exc_info=True)
            raise

    @classmethod
    def load(cls):
        """Load the singleton with prefetched fields, creating if missing."""
        cache_key = 'system_configuration'
        cached_config = cache.get(cache_key)
        if cached_config:
            return cached_config

        try:
            obj = cls.objects.prefetch_related(
                'current_session', 'current_term', 'current_term__academic_year'
            ).get(is_active=True)
            cache.set(cache_key, obj, timeout=3600)
            return obj
        except cls.DoesNotExist:
            obj = cls.get_or_create()
            cache.set(cache_key, obj, timeout=3600)
            return obj

    def update(self, current_session=None, current_term=None):
        """Update configuration with validation."""
        with transaction.atomic():
            if current_session is not None:
                self.current_session = current_session
            if current_term is not None:
                self.current_term = current_term
            self.full_clean()
            self.save()
            logger.info(f"Updated SystemConfiguration: session={self.current_session}, term={self.current_term}")

#
# # Optional: Signal to notify when config changes
# from django.db.models.signals import post_save
# from django.dispatch import receiver
#
# @receiver(post_save, sender=SystemConfiguration)
# def config_updated(sender, instance, **kwargs):
#     logger.info(f"SystemConfiguration updated at {instance.last_updated}")
#     # Add custom logic here (e.g., notify users, update caches)
# context_processors.py
from django.core.cache import cache

from config import settings
from school.models import SchoolInformation
from school.models.SystemConfiguration import SystemConfiguration


def academic_context(request):
    try:
        config = SystemConfiguration.get_solo()
        return {
            'current_session': config.current_session,
            'current_term': config.current_term,
        }
    except SystemConfiguration.DoesNotExist:
        return {}


def school_context(request):
    """
    Context processor to provide all SchoolInformation and SchoolConfig fields to all templates.
    Caches data for performance, with fallbacks for missing data.
    """
    # Try to get school_id from session or request for multi-school support
    school_id = request.session.get('school_id') or getattr(request, 'school_id', None)
    # cache_key = f"school_context_{school_id or 'default'}"

    # # Attempt to retrieve from cache
    # context = cache.get(cache_key)
    # if context:
    #     return context

    try:
        # Fetch school with config, prioritizing active schools
        school = SchoolInformation.objects.first()

        if school:
            context = {
                'school': {
                    'name': school.name,
                    'motto': school.motto,
                    'address': school.address,
                    'city': school.city,
                    'state': school.state,
                    'country': school.country,
                    'postal_code': school.postal_code,
                    'school_type': school.get_school_type_display(),
                    'school_type_raw': school.school_type,  # Raw value for logic
                    'school_code': school.school_code,
                    'established_year': school.established_year,
                    'accreditation': school.accreditation,
                    'latitude': school.latitude,
                    'longitude': school.longitude,
                    'landline': school.landline,
                    'mobile': school.mobile,
                    'email': school.email,
                    'secondary_email': school.secondary_email,
                    'website': school.website,
                    'logo': school.logo.url if school.logo else None,
                    'slug': school.slug,
                    'school_banner': school.school_banner.url if school.school_banner else None,
                    'mission_statement': school.mission_statement,
                    'social_media': {
                        'facebook': school.facebook or None,
                        'twitter': school.twitter or None,
                        'instagram': school.instagram or None,
                        'linkedin': school.linkedin or None,
                    },
                    'student_capacity': school.student_capacity,
                    'school_hours': school.school_hours,
                    'created_at': school.created_at.strftime('%Y-%m-%d %H:%M:%S') if school.created_at else None,
                    'updated_at': school.updated_at.strftime('%Y-%m-%d %H:%M:%S') if school.updated_at else None,
                },

            }
        else:
            # Fallback if no school is found
            context = {
                'school': {
                    'name': getattr(settings, 'DEFAULT_SCHOOL_NAME', 'EduTrack Academy'),
                    'motto': None,
                    'address': None,
                    'city': None,
                    'state': None,
                    'country': None,
                    'postal_code': None,
                    'school_type': None,
                    'school_type_raw': None,
                    'school_code': None,
                    'established_year': None,
                    'accreditation': None,
                    'latitude': None,
                    'longitude': None,
                    'landline': None,
                    'mobile': None,
                    'email': None,
                    'secondary_email': None,
                    'website': None,
                    'logo': None,
                    'slug': None,
                    'school_banner': None,
                    'mission_statement': None,
                    'social_media': {
                        'facebook': None,
                        'twitter': None,
                        'instagram': None,
                        'linkedin': None,
                    },
                    'student_capacity': None,
                    'school_hours': None,
                    'created_at': None,
                    'updated_at': None,
                },
                'school_config': {
                    'school_id': None,
                    'current_session': None,
                    'current_term': None,
                    'is_active': False,
                    'created_at': None,
                    'updated_at': None,
                }
            }

        # Cache the context for 1 hour (3600 seconds)
        # cache.set(cache_key, context, timeout=3600)
        return context

    except Exception as e:
        # Handle errors (e.g., database issues)
        print(f"Error in school_context: {e}")
        context = {
            'school': {
                'name': getattr(settings, 'DEFAULT_SCHOOL_NAME', 'EduTrack Academy'),
                'motto': None,
                'address': None,
                'city': None,
                'state': None,
                'country': None,
                'postal_code': None,
                'school_type': None,
                'school_type_raw': None,
                'school_code': None,
                'established_year': None,
                'accreditation': None,
                'latitude': None,
                'longitude': None,
                'landline': None,
                'mobile': None,
                'email': None,
                'secondary_email': None,
                'website': None,
                'logo': None,
                'slug': None,
                'school_banner': None,
                'mission_statement': None,
                'social_media': {
                    'facebook': None,
                    'twitter': None,
                    'instagram': None,
                    'linkedin': None,
                },
                'student_capacity': None,
                'school_hours': None,
                'created_at': None,
                'updated_at': None,
            },
            'school_config': {
                'school_id': None,
                'current_session': None,
                'current_term': None,
                'is_active': False,
                'created_at': None,
                'updated_at': None,
            }
        }
        cache.set(cache_key, context, timeout=3600)
        return context
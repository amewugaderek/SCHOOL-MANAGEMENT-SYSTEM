from django.contrib import admin

from school.models.AcademicYear import AcademicYear, AcademicTerm
from school.models.Department import Department
from school.models.GradeClass import GradeClass
from school.models.School import SchoolConfig, SchoolInformation
from school.models.Subject import Subject
from school.models.SystemConfiguration import SystemConfiguration


@admin.register(SystemConfiguration)
class SystemConfigurationAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        # Prevent adding more than one instance
        return not SystemConfiguration.objects.exists()

    def has_delete_permission(self, request, obj=None):
        # Prevent deletion of the singleton
        return False


@admin.register(SchoolConfig)
class SchoolConfigAdmin(admin.ModelAdmin):
    list_display = ('school', 'current_session', 'current_term', 'is_active', 'updated_at')
    list_filter = ('is_active', 'current_session', 'current_term')
    search_fields = ('school__name', 'current_session__name', 'current_term__name')
    ordering = ('school',)
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (("School Details", {"fields": ("school", "is_active")}),
                 ("Academic Information", {"fields": ("current_session", "current_term")}),
                 ("Timestamps", {"fields": ("created_at", "updated_at")}),)


@admin.register(SchoolInformation)
class SchoolInformationAdmin(admin.ModelAdmin):
    list_display = ('name', 'school_type', 'school_code', 'mobile', 'email', 'created_at')
    list_filter = ('school_type', 'created_at')
    search_fields = ('name', 'school_code', 'email', 'mobile')
    ordering = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (("School Details", {"fields": ("name", "motto", "address", "school_type", "school_code")}),
                 ("Contact Information", {"fields": ("landline", "mobile", "email", "website")}),
                 ("Branding", {"fields": ("logo", "school_banner", "slug")}),
                 ("Social Media", {"fields": ("facebook", "twitter", "instagram", "linkedin")}),
                 ("Timestamps", {"fields": ("created_at", "updated_at")}),)


@admin.register(AcademicYear)
class AcademicSessionAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active', 'start_date')
    search_fields = ('name',)
    ordering = ('-start_date',)
    readonly_fields = ('slug',)

    def save_model(self, request, obj, form, change):
        # Ensure only one session is active
        if obj.is_active:
            AcademicYear.objects.exclude(id=obj.id).update(is_active=False)
        super().save_model(request, obj, form, change)


@admin.register(AcademicTerm)
class AcademicTermAdmin(admin.ModelAdmin):
    list_display = ('name', 'academic_year', 'start_date', 'end_date', 'is_active')
    list_filter = ('academic_year', 'is_active')
    search_fields = ('name', 'academic_year__name')
    ordering = ('-academic_year__start_date', 'name')

    def save_model(self, request, obj, form, change):
        # Ensure only one term per session is active
        if obj.is_active:
            AcademicTerm.objects.filter(session=obj.session).exclude(id=obj.id).update(is_active=False)
        super().save_model(request, obj, form, change)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', "head", 'created_at', 'updated_at')
    search_fields = ('name', 'head__first_name', 'head__last_name')
    ordering = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('slug', 'created_at', 'updated_at')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'subject_type')
    list_filter = ('department', 'subject_type')
    search_fields = ('name', 'department__name')
    ordering = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('slug',)


@admin.register(GradeClass)
class GradeClassAdmin(admin.ModelAdmin):
    list_display = ('class_name', 'grade',)
    # list_filter = ('grade')
    search_fields = ('class_name', '')
    prepopulated_fields = {'slug': ('class_name',)}
    readonly_fields = ('slug',)

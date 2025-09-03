# your_app/management/commands/generate_fake_data.py
from django.core.management.base import BaseCommand
from faker import Faker
from school.models.School import SchoolInformation, SchoolConfig, SchoolType
from school.models.AcademicYear import AcademicYear, AcademicTerm
from random import choice


class Command(BaseCommand):
    help = 'Generates dummy data for a single school and its configuration.'

    def handle(self, *args, **kwargs):
        fake = Faker()

        # Get existing Academic Sessions and Terms (ensure these exist in the DB)
        academic_sessions = AcademicYear.objects.all()
        academic_terms = AcademicTerm.objects.all()

        if not academic_sessions or not academic_terms:
            self.stdout.write(self.style.WARNING('No academic sessions or terms found. Please create them first.'))
            return

        # Check if a school already exists, and avoid creating a duplicate
        if SchoolInformation.objects.exists():
            self.stdout.write(self.style.WARNING('A school already exists in the database.'))
            return

        # Generate a single SchoolInformation entry
        name = fake.company()
        school = SchoolInformation.objects.create(
            name=name,
            motto=fake.bs(),
            address=fake.address(),
            school_type=choice([x[0] for x in SchoolType.choices]),  # Random school type
            school_code=fake.unique.word(),
            landline=fake.phone_number()[:15],
            mobile=fake.phone_number()[:15],
            email=fake.email(),
            website=fake.url(),
            logo=None,  # You can leave it as None or use a random image if needed
            facebook=fake.url(),
            twitter=fake.url(),
            instagram=fake.url(),
            linkedin=fake.url(),
        )

        # Generate a SchoolConfig entry for the single school
        current_session = choice(academic_sessions)
        current_term = choice(academic_terms)

        SchoolConfig.objects.create(
            school=school,
            current_session=current_session,
            current_term=current_term,
            is_active=True,
        )

        self.stdout.write(self.style.SUCCESS(
            f'Successfully generated data for school: {school.name}, with code: {school.school_code}'))

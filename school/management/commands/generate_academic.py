# school/management/commands/generate_fake_data.py

from django.core.management.base import BaseCommand
from faker import Faker
from school.models.AcademicYear import AcademicYear
from datetime import timedelta, date
import random


class Command(BaseCommand):
    help = 'Generates dummy data for academic sessions and terms.'

    def handle(self, *args, **kwargs):
        fake = Faker()

        if AcademicYear.objects.exists():
            self.stdout.write(self.style.WARNING('Academic sessions already exist. Skipping creation.'))
            return

        # Create 3 academic years
        for year in range(2023, 2026):
            start_date = date(year, 9, 1)  # Start of school year (approx.)
            end_date = start_date.replace(year=start_date.year + 1)

            # Randomly choose a structure
            structure = random.choice(['terms', 'semesters'])

            academic_year = AcademicYear.objects.create(
                name=f"{year}/{year + 1}",
                start_date=start_date,
                end_date=end_date,
                structure=structure,
                is_active=(year == 2024)  # Only one active
            )

        self.stdout.write(self.style.SUCCESS('Successfully created academic sessions with terms/semesters.'))

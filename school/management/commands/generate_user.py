import random
from faker import Faker
from django.core.management.base import BaseCommand
from django.db import IntegrityError, transaction
from account.models import EducationalBackground, FinancialInformation, MedicalCondition
from authentication.models import User

fake = Faker()

class Command(BaseCommand):
    help = "Generate dummy data for the hostel management system"

    def add_arguments(self, parser):
        parser.add_argument(
            "--num_users",
            type=int,
            help="Specify the number of Users to generate",
        )

    def handle(self, *args, **kwargs):
        num_users = kwargs["num_users"]
        if not num_users:
            self.stdout.write(self.style.WARNING("⚠️ No number of users specified!"))
            return

        # Generate dummy data for Users
        for _ in range(num_users):
            try:
                # Start a transaction block to ensure atomicity
                with transaction.atomic():
                    # Create user with unique email and phone number
                    email = fake.email()
                    phone = fake.phone_number()[:10]  # Ensure the phone number is 10 digits
                    user = User.objects.create(
                        first_name=fake.first_name(),
                        middle_name=fake.first_name(),
                        last_name=fake.last_name(),
                        # Generate a full date (YYYY-MM-DD)
                        date_of_birth=fake.date_of_birth(minimum_age=18, maximum_age=65).strftime('%Y-%m-%d'),
                        gender=fake.random_element(elements=('Male', 'Female')),
                        email=email,
                        phone=phone,
                        address=fake.address(),
                        marital_status=fake.random_element(elements=('Single', 'Married', 'Divorced')),
                        user_type=fake.random_element(elements=('TEACHING', 'NON-TEACHING')),
                        known_allergies=fake.random_element(elements=('Peanuts', 'Dust', 'Pollen', 'None')),
                    )

                    # Create educational background for the user
                    EducationalBackground.objects.create(
                        user=user,
                        level_of_education=fake.random_element(elements=('School', 'Bachelor', 'Master', 'PhD')),
                        institution=fake.company(),
                        # Generate a random year of completion within a range
                        year_completed=fake.date(),
                        training_courses=fake.random_element(elements=('Course A', 'Course B', 'Course C')),
                    )

                    # Create financial information for the user
                    FinancialInformation.objects.create(
                        user=user,
                        ssnit_number=fake.ssn(),
                        bank_name=fake.company(),
                        bank_account_number=fake.phone_number()[:10],
                        bank_branch=fake.city(),
                        national_id_number=fake.numerify(text='############'),
                    )

                    # Create medical condition for the user
                    has_medical_condition = fake.random_element(elements=('True', 'False'))
                    MedicalCondition.objects.create(
                        user=user,
                        has_medical_condition=has_medical_condition,
                        condition_details=fake.text(max_nb_chars=100) if has_medical_condition == 'Yes' else None,
                        allergies=fake.random_element(elements=('Peanuts', 'Dust', 'None')),
                    )

                    self.stdout.write(self.style.SUCCESS(f"👤 Created user: {user.first_name} {user.last_name}"))

            except IntegrityError as e:
                self.stdout.write(self.style.ERROR(f"❌ Integrity error while creating user: {email} or {phone} already exists."))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"❌ Error while creating user: {str(e)}"))

        self.stdout.write(self.style.SUCCESS(f"\n✅ Successfully created {num_users} users!"))

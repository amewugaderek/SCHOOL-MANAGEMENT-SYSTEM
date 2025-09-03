from django.core.management.base import BaseCommand
from faker import Faker
from django.db import IntegrityError, transaction

from account.models import Student, Guardian, MedicalCondition, EmergencyContact, PickUpPerson
from school.models import Admission

fake = Faker()

class Command(BaseCommand):
    help = "Generate dummy data for student admissions"

    def add_arguments(self, parser):
        parser.add_argument(
            "--num_students",
            type=int,
            help="Specify the number of students to generate",
        )

    def handle(self, *args, **kwargs):
        num_students = kwargs["num_students"]

        if not num_students:
            self.stdout.write(self.style.WARNING("⚠️ No number of students specified!"))
            return

        # Generate dummy data for students
        for i in range(num_students):

            self.stdout.write(self.style.SUCCESS(f"👥 Creating student {i + 1}"))

            try:
                with transaction.atomic():  # Ensure atomicity
                    # Personal Details
                    first_name = fake.first_name()
                    middle_name = fake.first_name()
                    last_name = fake.last_name()
                    date_of_birth = fake.date_of_birth(minimum_age=5, maximum_age=18).strftime('%Y-%m-%d')
                    gender = fake.random_element(elements=('Male', 'Female'))
                    language_spoken = fake.random_element(elements=('English', 'Akan', 'Ga', 'Ewe'))
                    religion = fake.random_element(elements=('Christian', 'Muslim', 'Traditional', 'None'))
                    nationality = fake.random_element(elements=('Ghanaian', 'Nigerian', 'Ivorian'))
                    bus_stop_location = fake.city()
                    previous_school = fake.company()

                    # Guardian Details
                    guardian_name = fake.name()
                    guardian_phone = fake.phone_number()[:10]
                    guardian_email = fake.email()
                    guardian_address = fake.address()
                    guardian_relationship = fake.random_element(elements=('Father', 'Mother', 'Uncle', 'Aunt'))

                    # Emergency Contact Details
                    emergency_contact_name = fake.name()
                    emergency_contact_phone = fake.phone_number()[:10]
                    emergency_relationship = fake.random_element(elements=('Father', 'Mother', 'Uncle', 'Aunt'))
                    emergency_contact_address = fake.address()

                    # Pick-up Person Details
                    pick_up_person_1 = fake.name()
                    pick_up_person_1_phone = fake.phone_number()[:10]
                    pick_up_person_1_relationship = fake.random_element(
                        elements=('Father', 'Mother', 'Relative', 'Friend'))

                    pick_up_person_2 = fake.name()
                    pick_up_person_2_phone = fake.phone_number()[:10]
                    pick_up_person_2_relationship = fake.random_element(
                        elements=('Father', 'Mother', 'Relative', 'Friend'))

                    # Medical Information
                    medical_condition = fake.random_element(elements=('True', 'False'))
                    medical_condition_details = fake.text(max_nb_chars=100) if medical_condition == 'Yes' else None
                    physical_disability = fake.random_element(elements=('True', 'False'))
                    allergies = fake.text(max_nb_chars=100) if physical_disability == 'Yes' else None

                    # Class
                    class_name = fake.random_element(
                        elements=('Grade 1', 'Grade 2', 'Grade 3', 'Grade 4', 'Grade 5'))

                    # Create student and related records
                    student = Student.objects.create(
                        first_name=first_name,
                        middle_name=middle_name,
                        last_name=last_name,
                        date_of_birth=date_of_birth,
                        gender=gender,
                        language_spoken=language_spoken,
                        religion=religion,
                        previous_school=previous_school,
                        bus_stop_location=bus_stop_location,
                        nationality=nationality,
                        profile_pic=None  # Profile photo will be uploaded separately
                    )

                    Admission.objects.create(
                        student=student,
                        status="PENDING",
                        class_name=class_name,
                    )

                    Guardian.objects.create(
                        student=student,
                        name=guardian_name,
                        phone=guardian_phone,
                        email=guardian_email,
                        relationship=guardian_relationship,
                        address=guardian_address,
                    )

                    EmergencyContact.objects.create(
                        student=student,
                        name=emergency_contact_name,
                        phone=emergency_contact_phone,
                        relationship=emergency_relationship,
                        address=emergency_contact_address
                    )

                    MedicalCondition.objects.create(
                        student=student,
                        has_medical_condition=medical_condition,
                        condition_details=medical_condition_details,
                        physical_disability=physical_disability,
                        allergies=allergies
                    )

                    if pick_up_person_1:
                        PickUpPerson.objects.create(
                            student=student,
                            name=pick_up_person_1,
                            phone=pick_up_person_1_phone,
                            relationship=pick_up_person_1_relationship
                        )

                    if pick_up_person_2:
                        PickUpPerson.objects.create(
                            student=student,
                            name=pick_up_person_2,
                            phone=pick_up_person_2_phone,
                            relationship=pick_up_person_2_relationship
                        )

                    self.stdout.write(self.style.SUCCESS(f"✅ Created student {i + 1} successfully!"))

            except IntegrityError as e:
                self.stdout.write(self.style.ERROR(f"❌ Integrity error: {e}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"❌ Error creating student {i + 1}: {str(e)}"))

        self.stdout.write(self.style.SUCCESS(f"\n✅ Successfully created {num_students} students!"))

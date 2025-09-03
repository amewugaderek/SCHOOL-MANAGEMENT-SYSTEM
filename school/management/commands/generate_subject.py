from django.core.management.base import BaseCommand
from faker import Faker
from school.models.Subject import Subject
from school.models.Department import Department
fake = Faker()

class Command(BaseCommand):
    help = "Generate fake subjects for departments"

    def add_arguments(self, parser):
        parser.add_argument("--num", type=int, default=10, help="Number of subjects to create")

    def handle(self, *args, **kwargs):
        num = kwargs["num"]
        created = 0

        departments = Department.objects.all()
        if not departments.exists():
            self.stdout.write(self.style.ERROR("❌ No departments found. Create departments first."))
            return

        subject_types = [choice[0] for choice in Subject.SubjectType.choices]

        for _ in range(num):
            try:
                name = fake.unique.catch_phrase()
                description = fake.sentence(nb_words=10)
                subject_type = fake.random_element(subject_types)
                department = fake.random_element(elements=departments)

                subject = Subject(
                    name=name,
                    description=description,
                    subject_type=subject_type,
                    department=department
                )
                subject.save()
                created += 1
                self.stdout.write(self.style.SUCCESS(f"✅ Created subject: {subject}"))

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"❌ Error: {str(e)}"))

        self.stdout.write(self.style.SUCCESS(f"\n🎉 Created {created} subjects successfully."))

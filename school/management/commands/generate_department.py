from django.core.management.base import BaseCommand
from faker import Faker
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from school.models.Department import Department
from django.db import IntegrityError
from authentication.models import User
fake = Faker()



class Command(BaseCommand):
    help = "Generate fake departments"

    def add_arguments(self, parser):
        parser.add_argument(
            "--num",
            type=int,
            default=5,
            help="Number of departments to create"
        )

    def handle(self, *args, **kwargs):
        num = kwargs["num"]
        created_count = 0

        for i in range(num):
            try:
                name = fake.unique.company()
                description = fake.text(max_nb_chars=100)
                head = User.objects.order_by("?").first()  # Random user as head or None

                department = Department(
                    name=name,
                    description=description,
                    head=head,
                )

                department.save()
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"✅ Created department: {name}"))

            except IntegrityError:
                self.stdout.write(self.style.WARNING("⚠️ Skipping duplicate department name"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"❌ Error: {str(e)}"))

        self.stdout.write(self.style.SUCCESS(f"\n🎉 Successfully created {created_count} departments!"))

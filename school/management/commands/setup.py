import subprocess

from django.core.management.base import BaseCommand, CommandError
from faker import Faker
from django.core.management import call_command

from authentication.models import User
fake = Faker()


class Command(BaseCommand):
    help = "Setup the initial configuration for the Django project."

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE("🚀 Starting project setup..."))

        # 1. Flush database
        self.stdout.write(self.style.NOTICE("🧹 Flushing database..."))
        call_command('flush', '--no-input')

        # 2. Make migrations
        self.stdout.write(self.style.NOTICE("📐 Making migrations..."))
        call_command('makemigrations')

        # 3. Apply migrations
        self.stdout.write(self.style.NOTICE("🛠️ Applying migrations..."))
        call_command('migrate')

        # 4. Create Superuser if not exists
        if not User.objects.filter(is_superuser=True).exists():
            User.objects.create_superuser("systemadmin@gmail.com", "sudosu@1122", 'TEACHING')
            self.stdout.write(self.style.SUCCESS("✅ Superuser created: systemadmin@gmail.com / sudosu@1122"))
        else:
            self.stdout.write(self.style.WARNING("⚠️ Superuser already exists."))

        # 5. Run custom data generation commands

        custom_commands = [
            ("generate_academic", {}),
            ("generate_school", {}),
            ("generate_department", {}),
            ("generate_subject", {}),
            ("generate_user", {"num_users": 10}),
            ("generate_admission", {"num_students": 10}),
        ]

        for cmd, options in custom_commands:
            self.stdout.write(self.style.NOTICE(f"⚙️ Running {cmd}..."))
            try:
                call_command(cmd, **options)
                self.stdout.write(self.style.SUCCESS(f"✅ {cmd} completed."))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"❌ Failed to run {cmd}: {e}"))

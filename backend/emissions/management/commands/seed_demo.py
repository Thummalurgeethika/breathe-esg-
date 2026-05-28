from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from emissions.models import Company, CompanyMembership


class Command(BaseCommand):
    help = "Seeds a demo admin user + a demo company for local development."

    def handle(self, *args, **options):
        User = get_user_model()

        admin, created = User.objects.get_or_create(username="admin", defaults={"email": "admin@example.com"})
        if created:
            admin.set_password("admin")
            admin.is_staff = True
            admin.is_superuser = True
            admin.save()
            self.stdout.write(self.style.SUCCESS("Created user admin/admin"))
        else:
            self.stdout.write("User 'admin' already exists.")

        company, c_created = Company.objects.get_or_create(slug="breathe-demo", defaults={"name": "Breathe ESG Demo"})
        if c_created:
            self.stdout.write(self.style.SUCCESS("Created company 'Breathe ESG Demo' (slug breathe-demo)"))
        else:
            self.stdout.write("Company 'breathe-demo' already exists.")

        CompanyMembership.objects.get_or_create(company=company, user=admin, defaults={"role": CompanyMembership.Role.ADMIN})
        self.stdout.write(self.style.SUCCESS("Ensured admin membership in company."))


from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from django.db import transaction

User = get_user_model()


def ensure_admin_access_permission():
    return Permission.objects.get(
        content_type=ContentType.objects.get(
            app_label="wagtailadmin", model="admin"
        ),
        codename="access_admin",
    )


def ensure_group(name: str):
    group, _ = Group.objects.get_or_create(name=name)
    group.permissions.add(ensure_admin_access_permission())
    return group


class Command(BaseCommand):
    help = "Create a single Wagtail user"

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)
        parser.add_argument("--username")
        parser.add_argument("--password", required=True)
        parser.add_argument("--first-name", default="")
        parser.add_argument("--last-name", default="")
        parser.add_argument("--superuser", action="store_true")
        parser.add_argument("--groups", nargs="*", default=[])

    @transaction.atomic
    def handle(self, *args, **options):
        email = options["email"]
        username = options["username"] or email
        password = options["password"]
        first_name = options["first_name"]
        last_name = options["last_name"]
        is_super = options["superuser"]
        groups = options["groups"]

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "username": username,
                "first_name": first_name,
                "last_name": last_name,
                "is_active": True,
                "is_staff": True,
                "is_superuser": is_super,
            },
        )
        if created:
            user.set_password(password)
            user.save()

        if not user.is_superuser and not user.is_staff:
            user.is_staff = True
            user.save()

        for g in groups:
            grp = ensure_group(g)
            user.groups.add(grp)

        self.stdout.write(
            self.style.SUCCESS(f"{'Created' if created else 'Updated'} {email}")
        )

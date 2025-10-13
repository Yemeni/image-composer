import os
from pathlib import Path
from typing import Dict, Iterable, Optional

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandError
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


BOOLEAN_TRUE_VALUES = {"1", "true", "t", "yes", "y", "on"}


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def _load_env_file(path: Path) -> Dict[str, str]:
    env: Dict[str, str] = {}
    if not path.exists() or not path.is_file():
        raise CommandError(f"Environment file '{path}' does not exist")

    for line in path.read_text().splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" not in stripped:
            raise CommandError(
                f"Invalid line in environment file '{path}': {line!r}"
            )
        key, value = stripped.split("=", 1)
        env[key.strip()] = _strip_quotes(value)
    return env


def _locate_env_file(explicit: Optional[str]) -> Optional[Path]:
    if explicit:
        candidate = Path(explicit).expanduser()
        if not candidate.is_absolute():
            candidate = Path.cwd() / candidate
        return candidate

    from_env = os.environ.get("WAGTAIL_ENV_FILE")
    if from_env:
        candidate = Path(from_env).expanduser()
        if not candidate.is_absolute():
            candidate = Path.cwd() / candidate
        return candidate

    cwd = Path.cwd().resolve()
    for directory in (cwd, *cwd.parents):
        candidate = directory / ".env"
        if candidate.exists():
            return candidate
    return None


def _env_bool(values: Iterable[str]) -> bool:
    for value in values:
        if value is None:
            continue
        if value.strip().lower() in BOOLEAN_TRUE_VALUES:
            return True
    return False


def _split_groups(raw: Optional[str]) -> Iterable[str]:
    if not raw:
        return []
    return raw.split()


class Command(BaseCommand):
    help = "Create a single Wagtail user"

    def add_arguments(self, parser):
        parser.add_argument("--email")
        parser.add_argument("--username")
        parser.add_argument("--password")
        parser.add_argument("--first-name")
        parser.add_argument("--last-name")
        parser.add_argument("--superuser", action="store_true")
        parser.add_argument("--groups", nargs="*")
        parser.add_argument(
            "--env-file",
            help="Path to a .env file containing Wagtail user credentials",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        env_file_option = options.pop("env_file", None)
        env_path = _locate_env_file(env_file_option)
        env_values: Dict[str, str] = {}

        if env_path is not None:
            env_values = _load_env_file(env_path)

        email = (
            options.get("email")
            or os.environ.get("WAGTAIL_SUPERUSER_EMAIL")
            or env_values.get("WAGTAIL_SUPERUSER_EMAIL")
        )
        password = (
            options.get("password")
            or os.environ.get("WAGTAIL_SUPERUSER_PASSWORD")
            or env_values.get("WAGTAIL_SUPERUSER_PASSWORD")
        )
        if not email or not password:
            raise CommandError(
                "Email and password must be provided via options or environment"
            )

        username = (
            options.get("username")
            or os.environ.get("WAGTAIL_SUPERUSER_USERNAME")
            or env_values.get("WAGTAIL_SUPERUSER_USERNAME")
            or email
        )
        first_name = (
            options.get("first_name")
            or os.environ.get("WAGTAIL_SUPERUSER_FIRST_NAME")
            or env_values.get("WAGTAIL_SUPERUSER_FIRST_NAME")
            or ""
        )
        last_name = (
            options.get("last_name")
            or os.environ.get("WAGTAIL_SUPERUSER_LAST_NAME")
            or env_values.get("WAGTAIL_SUPERUSER_LAST_NAME")
            or ""
        )
        is_super = options.get("superuser") or _env_bool(
            (
                os.environ.get("WAGTAIL_SUPERUSER_SUPERUSER"),
                env_values.get("WAGTAIL_SUPERUSER_SUPERUSER"),
            )
        )

        groups_option = options.get("groups")
        groups: Iterable[str]
        if groups_option:
            groups = groups_option
        else:
            groups_env = (
                os.environ.get("WAGTAIL_SUPERUSER_GROUPS")
                or env_values.get("WAGTAIL_SUPERUSER_GROUPS")
            )
            groups = _split_groups(groups_env)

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

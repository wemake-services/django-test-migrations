from collections.abc import Sequence
from fnmatch import fnmatch
from typing import Final

from django.core.checks import CheckMessage
from django.core.checks import Warning as DjangoWarning

from django_test_migrations.checks._ignored import IGNORE_SETTING, is_ignored

CHECK_NAME: Final = 'django_test_migrations.checks.autonames'
"""We use this value as a unique identifier of this check."""


def check_migration_names(
    *args: object,
    **kwargs: object,
) -> Sequence[CheckMessage]:
    """
    Finds automatic names in available migrations.

    We use nested import here, because some versions of django fails otherwise.
    They do raise:
    ``django.core.exceptions.AppRegistryNotReady: Apps aren't loaded yet.``
    """
    from django.db.migrations.loader import MigrationLoader  # noqa: PLC0415

    loader = MigrationLoader(None, ignore_no_migrations=True)
    loader.load_disk()

    messages = []

    for app_label, migration_name in loader.disk_migrations:
        if is_ignored(app_label, migration_name):
            continue

        if fnmatch(migration_name, '????_auto_*'):
            messages.append(
                DjangoWarning(
                    (
                        f'Migration {app_label}.{migration_name} '
                        'has an automatic name.'
                    ),
                    hint=(
                        'Rename the migration to describe its contents, '
                        + "or if it's from a third party app, add to "
                        + IGNORE_SETTING
                    ),
                    id=f'{CHECK_NAME}.W001',
                ),
            )
    return messages


CHECKS: Final = (check_migration_names,)

from collections.abc import Sequence
from typing import Final

from django.core.checks import CheckMessage
from django.core.checks import Warning as DjangoWarning

from django_test_migrations.checks._ignored import IGNORE_SETTING, is_ignored

CHECK_NAME: Final = 'django_test_migrations.checks.initial'


def check_initial_migrations(
    *args: object,
    **kwargs: object,
) -> Sequence[CheckMessage]:
    """Find migrations with an implicit initial flag."""
    from django.db.migrations.loader import MigrationLoader  # noqa: PLC0415

    loader = MigrationLoader(None, load=False, ignore_no_migrations=True)
    loader.load_disk()
    messages = []
    for migration in loader.disk_migrations.values():
        if is_ignored(migration.app_label, migration.name):
            continue
        if migration.initial is None and all(
            app != migration.app_label for app, _ in migration.dependencies
        ):
            messages.append(
                DjangoWarning(
                    f'Migration {migration} is implicitly initial.',
                    hint=(
                        'Set initial = True on the migration class or add '
                        f'the migration to {IGNORE_SETTING}.'
                    ),
                    id=f'{CHECK_NAME}.W001',
                ),
            )
    return messages

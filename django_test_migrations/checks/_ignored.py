from typing import Final

from django.conf import settings

IGNORE_SETTING: Final = 'DTM_IGNORED_MIGRATIONS'


def is_ignored(app_label: str, migration_name: str) -> bool:
    """Check the configured exclusions for a migration or its entire app."""
    ignored: frozenset[tuple[str, str]] = getattr(
        settings,
        IGNORE_SETTING,
        frozenset(),
    )
    return (app_label, migration_name) in ignored or (app_label, '*') in ignored

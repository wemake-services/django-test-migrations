from importlib import import_module

import pytest
from django.core.checks import Tags, run_checks


@pytest.mark.django_db
@pytest.mark.parametrize(
    ('initial', 'dependencies', 'warns'),
    [
        (None, [], True),
        (None, [('auth', '0001_initial')], True),
        (None, [('main_app', '0001_initial')], False),
        (False, [], False),
        (True, [], False),
    ],
)
def test_initial_migration_check(
    monkeypatch,
    initial,
    dependencies,
    warns,
):
    """Warn only when Django infers that a migration is initial."""
    migration = import_module('main_app.migrations.0002_someitem_is_clean')
    monkeypatch.setattr(migration.Migration, 'initial', initial)
    monkeypatch.setattr(migration.Migration, 'dependencies', dependencies)
    messages = [
        warning.msg
        for warning in run_checks(tags=[Tags.compatibility])
        if warning.id == 'django_test_migrations.checks.initial.W001'
    ]

    expected = (
        'Migration main_app.0002_someitem_is_clean is implicitly initial.'
    )
    expected_messages = [expected] if warns else []
    assert messages == expected_messages

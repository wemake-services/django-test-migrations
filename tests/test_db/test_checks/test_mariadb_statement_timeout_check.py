import pytest

from django_test_migrations.db.checks.statement_timeout import (
    check_statement_timeout_setting,
)

ALL_CONNECTIONS_MOCK_PATH = (
    'django_test_migrations.db.checks.statement_timeout.connections.all'
)


@pytest.fixture
def mariadb_connection_mock_factory(mocker):
    """Factory of MariaDB connection mocks.

    MariaDB reports ``MAX_STATEMENT_TIME`` in seconds
    as a ``double``, unlike MySQL's milliseconds.
    The first ``fetchone`` call answers the ``VERSION`` query,
    the second one the ``MAX_STATEMENT_TIME`` query.
    """

    def factory(statement_timeout):
        connection_mock = mocker.MagicMock(vendor='mysql')
        cursor_mock = connection_mock.cursor.return_value
        cursor_mock = cursor_mock.__enter__.return_value
        cursor_mock.fetchone.side_effect = [
            ('10.11.2-MariaDB',),
            (statement_timeout,),
        ]
        return connection_mock

    return factory


@pytest.mark.parametrize('statement_timeout', [0.5, 20, 1800])
def test_mariadb_statement_timeout_in_seconds(
    mocker,
    mariadb_connection_mock_factory,
    statement_timeout,
):
    """Ensure MariaDB seconds are not treated as milliseconds."""
    connection_mock = mariadb_connection_mock_factory(statement_timeout)
    mocker.patch(ALL_CONNECTIONS_MOCK_PATH, return_value=[connection_mock])
    assert not check_statement_timeout_setting()


def test_mariadb_statement_timeout_too_high(
    mocker,
    mariadb_connection_mock_factory,
):
    """Ensure MariaDB timeout over the limit in seconds returns W002."""
    connection_mock = mariadb_connection_mock_factory(3600)
    mocker.patch(ALL_CONNECTIONS_MOCK_PATH, return_value=[connection_mock])
    check_messages = check_statement_timeout_setting()
    assert len(check_messages) == 1
    assert check_messages[0].id.endswith('W002')
    assert '3600000 ms' in str(check_messages[0].msg)


def test_mariadb_statement_timeout_not_set(
    mocker,
    mariadb_connection_mock_factory,
):
    """Ensure W001 names the actual MariaDB setting."""
    connection_mock = mariadb_connection_mock_factory(0)
    mocker.patch(ALL_CONNECTIONS_MOCK_PATH, return_value=[connection_mock])
    check_messages = check_statement_timeout_setting()
    assert len(check_messages) == 1
    assert check_messages[0].id.endswith('W001')
    assert '"MAX_STATEMENT_TIME"' in str(check_messages[0].msg)

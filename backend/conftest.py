import pytest

from django.db import connections
from django.db.models.signals import pre_migrate
from rest_framework.test import APIClient

from posts.tests.factories import UserFactory

_BETTER_AUTH_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS "user" (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(254) UNIQUE NOT NULL,
    username VARCHAR(150) UNIQUE NOT NULL,
    bio TEXT,
    avatar VARCHAR(500),
    banner VARCHAR(500),
    "createdAt" TIMESTAMP WITH TIME ZONE,
    "updatedAt" TIMESTAMP WITH TIME ZONE
);
CREATE TABLE IF NOT EXISTS account (
    id VARCHAR(255) PRIMARY KEY,
    "accountId" VARCHAR(255) NOT NULL,
    "providerId" VARCHAR(255) NOT NULL,
    "userId" VARCHAR(255) NOT NULL REFERENCES "user" ("id") DEFERRABLE INITIALLY DEFERRED,
    password TEXT,
    "createdAt" TIMESTAMP WITH TIME ZONE,
    "updatedAt" TIMESTAMP WITH TIME ZONE
);
CREATE TABLE IF NOT EXISTS "users_user_following" (
    id BIGSERIAL PRIMARY KEY,
    from_user_id VARCHAR(255) NOT NULL REFERENCES "user" ("id") DEFERRABLE INITIALLY DEFERRED,
    to_user_id VARCHAR(255) NOT NULL REFERENCES "user" ("id") DEFERRABLE INITIALLY DEFERRED,
    UNIQUE (from_user_id, to_user_id)
);
"""


def _create_better_auth_tables(sender, using="default", **kwargs):
    connection = connections[using]
    with connection.cursor() as cursor:
        cursor.execute(_BETTER_AUTH_TABLES_SQL)


@pytest.fixture(scope="session", autouse=True)
def django_db_modify_db_settings():
    """Cria as tabelas do Better Auth antes do migrate.

    User é unmanaged (managed=False), então o Django não cria "user".
    O admin (e os posts) referenciam essa tabela durante o migrate.
    """
    pre_migrate.connect(_create_better_auth_tables)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return UserFactory()


@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client

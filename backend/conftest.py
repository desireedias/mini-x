import pytest

from django.db import connection
from rest_framework.test import APIClient

from posts.tests.factories import UserFactory


@pytest.fixture(scope="session", autouse=True)
def create_better_auth_user_table(django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        with connection.cursor() as cursor:
            cursor.execute("""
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
                )
                """)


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

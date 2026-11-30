import uuid

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.db import connection
from rest_framework import serializers

User = get_user_model()


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password")
        extra_kwargs = {"id": {"read_only": True}}

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create(
            id=str(uuid.uuid4()),
            name=validated_data["username"],
            username=validated_data["username"],
            email=validated_data["email"],
        )

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO account (
                    id, "accountId", "providerId", "userId",
                    password, "createdAt", "updatedAt"
                )
                VALUES (%s, %s, %s, %s, %s, NOW(), NOW())
                """,
                [
                    str(uuid.uuid4()),
                    user.id,
                    "credential",
                    user.id,
                    make_password(password),
                ],
            )

        return user


class UserProfileSerializer(serializers.ModelSerializer):
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "name",
            "username",
            "email",
            "bio",
            "avatar",
            "banner",
            "followers_count",
            "following_count",
        )

    def get_followers_count(self, obj):

        try:
            return obj.followers.count()
        except Exception:
            return 0

    def get_following_count(self, obj):

        try:
            return obj.following.count()
        except Exception:
            return 0

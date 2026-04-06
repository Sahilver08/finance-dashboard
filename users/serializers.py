from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """
    Handles new user registration.
    Password is write-only and hashed before saving.
    """
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={"input_type": "password"},
        help_text="Minimum 8 characters.",
    )

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "first_name", "last_name")
        read_only_fields = ("id",)

    def create(self, validated_data):
        # Always register with the default 'viewer' role.
        # Only admins can escalate roles via the update endpoint.
        user = User.objects.create_user(**validated_data)
        return user


class UserSerializer(serializers.ModelSerializer):
    """
    Read-only representation of a user (returned in list / detail views).
    """

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "is_active",
            "date_joined",
        )
        read_only_fields = fields


class UserUpdateSerializer(serializers.ModelSerializer):
    """
    Allows admins to change a user's role and/or active status.
    """

    class Meta:
        model = User
        fields = ("role", "is_active")

    def validate_role(self, value):
        allowed = [choice[0] for choice in User.Role.choices]
        if value not in allowed:
            raise serializers.ValidationError(
                f"Invalid role. Allowed values: {', '.join(allowed)}."
            )
        return value

from rest_framework import serializers

from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    """
    Full serializer for Transaction objects.
    - `created_by` is auto-set from the request user on create.
    - `amount` must be strictly positive.
    - All required fields are validated by DRF automatically.
    """

    created_by_username = serializers.CharField(
        source="created_by.username", read_only=True
    )

    class Meta:
        model = Transaction
        fields = (
            "id",
            "amount",
            "type",
            "category",
            "date",
            "description",
            "created_by",
            "created_by_username",
            "is_deleted",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "created_by",
            "created_by_username",
            "is_deleted",
            "created_at",
            "updated_at",
        )

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Amount must be a positive number greater than zero."
            )
        return value

    def validate_type(self, value):
        allowed = [choice[0] for choice in Transaction.TransactionType.choices]
        if value not in allowed:
            raise serializers.ValidationError(
                f"Invalid type. Allowed values: {', '.join(allowed)}."
            )
        return value

    def create(self, validated_data):
        # Associate the transaction with the authenticated request user.
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)


class TransactionListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer used for the 'recent transactions' list
    inside the dashboard summary response.
    """

    class Meta:
        model = Transaction
        fields = ("id", "amount", "type", "category", "date", "description")

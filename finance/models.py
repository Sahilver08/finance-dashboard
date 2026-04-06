from django.conf import settings
from django.db import models


class TransactionManager(models.Manager):
    """
    Default manager that excludes soft-deleted records.
    Use Transaction.all_objects.all() to include deleted records.
    """

    def get_queryset(self):
        return super().get_queryset().filter(is_deleted=False)


class Transaction(models.Model):
    """
    Represents a single financial transaction (income or expense).
    Supports soft deletion via the `is_deleted` flag.
    """

    class TransactionType(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expense"

    class Category(models.TextChoices):
        SALARY = "salary", "Salary"
        INVESTMENT = "investment", "Investment"
        RENT = "rent", "Rent"
        UTILITIES = "utilities", "Utilities"
        FOOD = "food", "Food"
        TRANSPORT = "transport", "Transport"
        HEALTHCARE = "healthcare", "Healthcare"
        ENTERTAINMENT = "entertainment", "Entertainment"
        EDUCATION = "education", "Education"
        OTHER = "other", "Other"

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Must be a positive decimal value.",
    )
    type = models.CharField(
        max_length=10,
        choices=TransactionType.choices,
        help_text="Whether this is income or an expense.",
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER,
        help_text="Broad category for grouping transactions.",
    )
    date = models.DateField(help_text="Date the transaction occurred.")
    description = models.TextField(
        blank=True,
        default="",
        help_text="Optional notes about the transaction.",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="transactions",
        help_text="The admin user who recorded this transaction.",
    )
    is_deleted = models.BooleanField(
        default=False,
        help_text="Soft-delete flag. Deleted transactions are hidden from normal queries.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Managers
    objects = TransactionManager()           # excludes soft-deleted (default)
    all_objects = models.Manager()           # includes soft-deleted

    class Meta:
        ordering = ["-date", "-created_at"]
        verbose_name = "Transaction"
        verbose_name_plural = "Transactions"
        indexes = [
            models.Index(fields=["date"]),
            models.Index(fields=["type"]),
            models.Index(fields=["category"]),
        ]

    def __str__(self):
        return f"{self.get_type_display()} | {self.category} | {self.amount} on {self.date}"

    def soft_delete(self):
        """Mark record as deleted without removing it from the database."""
        self.is_deleted = True
        self.save(update_fields=["is_deleted", "updated_at"])

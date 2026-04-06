from django.contrib import admin

from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """
    Admin interface for Transaction model.
    Supports listing, filtering, and searching transactions.
    """
    list_display = (
        "id", "type", "category", "amount", "date",
        "created_by", "is_deleted", "created_at",
    )
    list_filter = ("type", "category", "is_deleted", "date")
    search_fields = ("description", "category", "created_by__username")
    readonly_fields = ("created_at", "updated_at", "created_by")
    ordering = ("-date",)

    def get_queryset(self, request):
        # Show all records (including soft-deleted) in the admin.
        return Transaction.all_objects.all()

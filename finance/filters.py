import django_filters

from .models import Transaction


class TransactionFilter(django_filters.FilterSet):
    """
    Enables query-param based filtering on the transaction list endpoint.

    Supported params:
        ?type=income|expense
        ?category=salary|rent|...
        ?date_from=YYYY-MM-DD
        ?date_to=YYYY-MM-DD
    """

    date_from = django_filters.DateFilter(field_name="date", lookup_expr="gte")
    date_to = django_filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = Transaction
        fields = ["type", "category", "date_from", "date_to"]

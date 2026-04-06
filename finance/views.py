from django.db.models import DecimalField, Sum
from django.db.models.functions import Coalesce
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import fields as rf_fields
from rest_framework import filters, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend

from core.pagination import StandardResultsSetPagination
from core.permissions import IsAdminRole, IsAnalystOrAdmin

from .filters import TransactionFilter
from .models import Transaction
from .serializers import TransactionListSerializer, TransactionSerializer


class TransactionViewSet(viewsets.ModelViewSet):
    """
    ViewSet providing CRUD operations on Transaction records.

    Permissions:
        list / retrieve  →  analyst or admin
        create           →  admin only
        update / destroy →  admin only

    Features:
        - Pagination (10 items per page)
        - Search by description or category keyword
        - Filter by type, category, date range
        - Soft delete (records are flagged, not removed)
    """

    serializer_class = TransactionSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = TransactionFilter
    search_fields = ["description", "category"]
    ordering_fields = ["date", "amount", "created_at"]
    ordering = ["-date"]

    def get_queryset(self):
        # Only return non-deleted transactions; select_related avoids N+1 on created_by.
        return Transaction.objects.select_related("created_by").all()

    def get_permissions(self):
        """
        Apply granular permissions per action instead of a single class-wide rule.
        """
        if self.action in ("list", "retrieve"):
            permission_classes = [IsAnalystOrAdmin]
        else:
            permission_classes = [IsAdminRole]
        return [permission() for permission in permission_classes]

    def destroy(self, request, *args, **kwargs):
        """
        Soft delete: sets is_deleted=True instead of removing the DB row.
        """
        transaction = self.get_object()
        transaction.soft_delete()
        return Response(
            {"detail": "Transaction soft-deleted successfully."},
            status=status.HTTP_200_OK,
        )


class DashboardSummaryView(APIView):
    """
    GET /api/finance/dashboard/

    Returns aggregated financial data:
        - total_income
        - total_expenses
        - net_balance
        - category_breakdown  (list of {category, type, total})
        - recent_transactions (last 5)

    Accessible by analyst and admin roles.
    """

    permission_classes = [IsAnalystOrAdmin]

    @extend_schema(
        responses=inline_serializer(
            name="DashboardSummary",
            fields={
                "total_income": rf_fields.CharField(),
                "total_expenses": rf_fields.CharField(),
                "net_balance": rf_fields.CharField(),
                "category_breakdown": rf_fields.ListField(),
                "recent_transactions": rf_fields.ListField(),
            },
        )
    )
    def get(self, request):
        qs = Transaction.objects.all()  # already excludes soft-deleted

        # ── Aggregate totals ──────────────────────────────────────────────
        zero = Coalesce(Sum("amount"), 0, output_field=DecimalField())

        total_income = qs.filter(type="income").aggregate(total=zero)["total"]
        total_expenses = qs.filter(type="expense").aggregate(total=zero)["total"]
        net_balance = total_income - total_expenses

        # ── Category-wise breakdown ───────────────────────────────────────
        category_breakdown = (
            qs.values("category", "type")
            .annotate(total=Coalesce(Sum("amount"), 0, output_field=DecimalField()))
            .order_by("category", "type")
        )

        # ── Recent transactions (last 5) ──────────────────────────────────
        recent = qs.order_by("-date", "-created_at")[:5]

        return Response(
            {
                "total_income": str(total_income),
                "total_expenses": str(total_expenses),
                "net_balance": str(net_balance),
                "category_breakdown": list(category_breakdown),
                "recent_transactions": TransactionListSerializer(
                    recent, many=True
                ).data,
            }
        )

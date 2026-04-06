from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """
    Default pagination: 10 items per page, up to 100.
    Clients can override page size via the `page_size` query param.
    """
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100

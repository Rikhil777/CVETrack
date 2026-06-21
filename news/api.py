from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from .models import NewsArticle
from .serializers import NewsArticleSerializer


class NewsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset           = NewsArticle.objects.all()
    serializer_class   = NewsArticleSerializer
    permission_classes = [IsAuthenticated]
    filter_backends    = [filters.SearchFilter, filters.OrderingFilter]
    search_fields      = ['title', 'summary', 'source']
    ordering_fields    = ['published_date', 'source']
    ordering           = ['-published_date']

    def get_queryset(self):
        queryset = NewsArticle.objects.all()

        # Filter by source via ?source=BleepingComputer
        source = self.request.query_params.get('source', '')
        if source:
            queryset = queryset.filter(source__icontains=source)

        return queryset
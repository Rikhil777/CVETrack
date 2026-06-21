from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import WatchlistEntry
from .serializers import WatchlistSerializer


class WatchlistViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class   = WatchlistSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Very important — users can only see THEIR OWN watchlist
        # request.user is automatically available from the session
        return WatchlistEntry.objects.filter(
            user=self.request.user
        ).select_related('vulnerability')
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from .models import Vulnerability
from .serializers import VulnerabilitySerializer


class CVEViewSet(viewsets.ReadOnlyModelViewSet):
    # ReadOnlyModelViewSet gives us list + retrieve automatically
    # No create/update/delete — this is a read-only API

    queryset           = Vulnerability.objects.all()
    serializer_class   = VulnerabilitySerializer
    permission_classes = [IsAuthenticated]   # must be logged in to use API

    # These enable ?search= and ?ordering= query params automatically
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields   = ['cve_id', 'description']
    ordering_fields = ['cvss_score', 'published_date', 'severity']
    ordering        = ['-published_date']    # default ordering

    # Use cve_id in the URL instead of the database pk
    # So URL is /api/cves/CVE-2024-1234/ instead of /api/cves/42/
    lookup_field = 'cve_id'

    def get_queryset(self):
        queryset = Vulnerability.objects.all()

        # Manual severity filter via ?severity=CRITICAL
        severity = self.request.query_params.get('severity', '')
        if severity:
            queryset = queryset.filter(severity=severity.upper())

        # Manual score filter via ?min_score=7.0
        min_score = self.request.query_params.get('min_score', '')
        if min_score:
            try:
                queryset = queryset.filter(cvss_score__gte=float(min_score))
            except ValueError:
                pass   # ignore invalid values

        return queryset

    # Custom endpoint: GET /api/cves/stats/
    # @action adds an extra URL on top of the standard list/retrieve
    @action(detail=False, methods=['get'], url_path='stats')
    def stats(self, request):
        severity_counts = (
            Vulnerability.objects
            .values('severity')
            .annotate(count=Count('id'))
            .order_by('severity')
        )

        total = Vulnerability.objects.count()

        return Response({
            'total': total,
            'by_severity': list(severity_counts),
            'highest_score': (
                Vulnerability.objects
                .exclude(cvss_score__isnull=True)
                .order_by('-cvss_score')
                .values('cve_id', 'cvss_score', 'severity')
                .first()
            ),
        })
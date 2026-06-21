from rest_framework import serializers
from .models import WatchlistEntry


class WatchlistSerializer(serializers.ModelSerializer):
    # Pull fields from the related Vulnerability object
    cve_id      = serializers.CharField(source='vulnerability.cve_id')
    severity    = serializers.CharField(source='vulnerability.severity')
    cvss_score  = serializers.FloatField(source='vulnerability.cvss_score')
    description = serializers.CharField(source='vulnerability.description')
    detail_url  = serializers.SerializerMethodField()

    class Meta:
        model  = WatchlistEntry
        fields = [
            'id',
            'cve_id',
            'severity',
            'cvss_score',
            'description',
            'notes',
            'added_at',
            'detail_url',
        ]

    def get_detail_url(self, obj):
        return f'/cve/{obj.vulnerability.cve_id}/'
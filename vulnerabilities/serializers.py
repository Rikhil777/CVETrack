from rest_framework import serializers
from .models import Vulnerability


class VulnerabilitySerializer(serializers.ModelSerializer):
    # This adds an extra read-only field that doesn't exist on the model
    # It gives a direct URL to the CVE detail page
    detail_url = serializers.SerializerMethodField()

    class Meta:
        model  = Vulnerability
        # List every field you want to appear in the JSON response
        fields = [
            'id',
            'cve_id',
            'description',
            'severity',
            'cvss_score',
            'published_date',
            'modified_date',
            'references',
            'detail_url',
        ]

    def get_detail_url(self, obj):
        # obj is the Vulnerability instance
        return f'/cve/{obj.cve_id}/'
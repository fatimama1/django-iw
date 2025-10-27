from django_filters.rest_framework import DjangoFilterBackend

from apps.campaigns.api.filters import CampaignFilter
from apps.campaigns.api.v1.agency.serializers import CampaignListAsAgencySerializer
from core.api.views import AppGenericViewSet, AppListModelMixin
from models.models import Campaign


class CampaignView(AppListModelMixin, AppGenericViewSet):
    """View для получения списка кампаний агентства c поддержкой фильтров:
    - created_before
    - created_after
    - ids (через запятую).
    """

    http_method_names = ("get",)
    queryset = Campaign.objects.order_by("name")
    serializer_class = CampaignListAsAgencySerializer

    filter_backends = (DjangoFilterBackend,)
    filterset_class = CampaignFilter

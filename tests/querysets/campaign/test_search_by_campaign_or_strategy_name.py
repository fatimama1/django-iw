# flake8: noqa: AAA01
import pytest

from models.models import Campaign

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    ("campaign_name", "strategy_name", "search_value", "expected"),
    [
        ("Alpha", None, "alpha", True),
        ("Beta", None, "alpha", False),
        ("Gamma", "Yandex Auto", "auto", True),
        ("Gamma", "Google Ads", "auto", False),
    ],
)
def test_search_by_campaign_or_strategy_name(factory, campaign_name, strategy_name, search_value, expected):
    # Arrange
    campaign = factory.campaign(name=campaign_name)
    if strategy_name:
        factory.strategy(name=strategy_name, campaign=campaign)

    # Act
    search_func = Campaign.objects.search_by_campaign_or_strategy_name
    result_qs = search_func(search_value)

    # Assert
    if expected:
        assert campaign in result_qs
    else:
        assert campaign not in result_qs

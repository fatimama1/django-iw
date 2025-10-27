# flake8: noqa: AAA01
import pytest

pytestmark = pytest.mark.django_db


@pytest.fixture
def url():
    return "/api/v1/agency/campaigns/"


@pytest.fixture
def create_campaign(factory):
    """Фабрика кампаний.

    Args:
        factory: фабрика для создания объектов Campaign.

    Returns:
        Callable: функция для создания кампаний c указанными параметрами.

    """

    def _create(name="Campaign"):
        return factory.campaign(name=name)

    return _create


@pytest.fixture
def create_strategy(factory, create_campaign):
    """Фабрика стратегий, создаёт кампанию при необходимости.

    Args:
        factory: фабрика для создания объектов Strategy.
        create_campaign: callable для создания кампаний.

    Returns:
        Callable: функция для создания стратегий c указанными параметрами.

    """

    def _create(name="Strategy", campaign=None):
        if campaign is None:
            campaign = create_campaign()
        return factory.strategy(name=name, campaign=campaign)

    return _create


def test_search_campaign_name(as_anon, create_campaign, url):
    # Arrange
    c1 = create_campaign(name="Alpha Campaign")
    create_campaign(name="Beta Campaign")

    # Act
    response = as_anon.get(f"{url}?search=alpha")["results"]
    ids = {c["id"] for c in response}

    # Assert
    assert c1.id in ids
    assert len(ids) == 1


def test_search_strategy_name(as_anon, create_strategy, url):
    # Arrange
    campaign = create_strategy(name="Yandex Auto").campaign
    create_strategy(name="Google Ads")

    # Act
    response = as_anon.get(f"{url}?search=auto")["results"]
    ids = {c["id"] for c in response}

    # Assert
    assert campaign.id in ids
    assert len(ids) == 1

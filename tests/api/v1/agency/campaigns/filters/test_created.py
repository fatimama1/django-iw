# flake8: noqa: AAA01
import pytest
from freezegun import freeze_time
from rest_framework.test import APIClient

from models.models.campaign import Campaign

HTTP_OK = 200


@pytest.fixture
def client():
    """Возвращает APIClient для тестирования эндпоинтов.

    Returns:
        APIClient: клиент для выполнения API-запросов

    """
    return APIClient()


@pytest.fixture
def campaigns():
    """Создает три кампании c разными датами создания для тестов фильтров.

    Returns:
        tuple[Campaign, Campaign, Campaign]: три кампании c разными created_at

    """
    with freeze_time("2025-01-01"):
        c1 = Campaign.objects.create(name="Campaign 1")
    with freeze_time("2025-01-05"):
        c2 = Campaign.objects.create(name="Campaign 2")
    with freeze_time("2025-01-10"):
        c3 = Campaign.objects.create(name="Campaign 3")
    return c1, c2, c3


def get_ids(response):
    """Извлекает ID кампаний из ответа API c учетом пагинации.

    Args:
        response: объект ответа от APIClient

    Returns:
        list[int]: список ID кампаний

    """
    data = response.json()
    results = data.get("results", data)
    return [c["id"] for c in results]


@pytest.mark.django_db
def test_created_after_filter(client, campaigns):
    """Фильтр created_after: возвращаются кампании, созданные после указанной даты."""
    # Arrange
    _c1, c2, c3 = campaigns
    url = "/api/v1/agency/campaigns/?created_after=2025-01-05"

    # Act
    response = client.get(url)

    # Assert
    assert response.status_code == HTTP_OK
    assert set(get_ids(response)) == {c2.id, c3.id}


@pytest.mark.django_db
def test_created_before_filter(client, campaigns):
    """Фильтр created_before: возвращаются кампании, созданные до указанной даты."""
    # Arrange
    c1, c2, _c3 = campaigns
    url = "/api/v1/agency/campaigns/?created_before=2025-01-05"

    # Act
    response = client.get(url)

    # Assert
    assert response.status_code == HTTP_OK
    assert set(get_ids(response)) == {c1.id, c2.id}


@pytest.mark.django_db
def test_created_after_and_before_filter(client, campaigns):
    """Фильтр по диапазону дат: created_after и created_before."""
    # Arrange
    _c1, c2, _c3 = campaigns
    url = "/api/v1/agency/campaigns/?created_after=2025-01-02&created_before=2025-01-08"

    # Act
    response = client.get(url)

    # Assert
    assert response.status_code == HTTP_OK
    assert set(get_ids(response)) == {c2.id}


@pytest.mark.django_db
def test_invalid_date_filter(client, campaigns):
    """Фильтр c некорректной датой: возвращаются все кампании."""
    # Arrange
    c1, c2, c3 = campaigns
    url = "/api/v1/agency/campaigns/?created_after=invalid-date"

    # Act
    response = client.get(url)

    # Assert
    assert response.status_code == HTTP_OK
    assert set(get_ids(response)) == {c1.id, c2.id, c3.id}


@pytest.mark.django_db
def test_iso_datetime_filter(client, campaigns):
    """Фильтрация c датой в формате ISO datetime."""
    # Arrange
    c1, c2, c3 = campaigns

    # Act
    response_after = client.get("/api/v1/agency/campaigns/?created_after=2025-01-05T00:00:00Z")
    response_before = client.get("/api/v1/agency/campaigns/?created_before=2025-01-05T23:59:59Z")

    # Assert
    assert set(get_ids(response_after)) == {c2.id, c3.id}
    assert set(get_ids(response_before)) == {c1.id, c2.id}

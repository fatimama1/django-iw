# flake8: noqa: AAA01
import pytest

pytestmark = pytest.mark.django_db


@pytest.fixture
def url():
    return "/api/v1/agency/campaigns/"


@pytest.mark.parametrize(("ids", "expected_count"), [(1, 1), (2, 2)])
def test_filter_ids(as_anon, factory, url, ids, expected_count):
    # Arrange
    campaigns = factory.cycle(3).campaign()
    selected_ids = ",".join(str(c.id) for c in campaigns[:ids])

    # Act
    response = as_anon.get(f"{url}?ids={selected_ids}")["results"]
    resp_ids = {c["id"] for c in response}

    # Assert
    assert resp_ids == {c.id for c in campaigns[:ids]}
    assert len(resp_ids) == expected_count

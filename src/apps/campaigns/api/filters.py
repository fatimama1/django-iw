import datetime
from datetime import date, time

import django_filters
from dateutil.parser import isoparse

from models.models.campaign import Campaign

DATE_LENGTH = 10


class NumberInFilter(django_filters.BaseInFilter, django_filters.NumberFilter):
    """Фильтр по списку числовых ID c использованием параметра `ids=1,2,3`."""


class CampaignFilter(django_filters.FilterSet):
    """FilterSet для модели Campaign c фильтрацией по диапазону дат, поиском и списком ID."""

    created_after = django_filters.CharFilter(method="filter_created_after")
    created_before = django_filters.CharFilter(method="filter_created_before")
    ids = NumberInFilter(field_name="id", lookup_expr="in")
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = Campaign
        fields = ["created_at", "ids", "search"]

    @staticmethod
    def _parse_date(value: str, *, is_after: bool = True) -> datetime.datetime | None:
        """Парсинг строки даты 'YYYY-MM-DD' или ISO в UTC-aware datetime.

        Args:
            value (str): Строка даты в формате 'YYYY-MM-DD' или ISO.
            is_after (bool): True для начала дня, False для конца дня.

        Returns:
            Optional[datetime.datetime]: Дата c временной зоной UTC, либо None при ошибке.

        """
        try:
            if not value:
                return None

            if len(value) == DATE_LENGTH:
                base_date = date.fromisoformat(value)
                return datetime.datetime.combine(
                    base_date,
                    time.min if is_after else time.max,
                    tzinfo=datetime.UTC,
                )

            dt = isoparse(value)
            return dt.astimezone(datetime.UTC) if dt.tzinfo else dt.replace(tzinfo=datetime.UTC)
        except (ValueError, TypeError):
            return None

    def filter_created_after(self, queryset, _name, value):
        """Фильтрует queryset по кампаниям, созданным после указанной даты.

        Args:
            queryset (QuerySet): Исходный queryset.
            _name (str): Имя поля (не используется).
            value (str): Строка даты для фильтрации.

        Returns:
            QuerySet: Отфильтрованный queryset c кампаниями, созданными после даты.

        """
        dt = self._parse_date(value, is_after=True)
        if dt:
            queryset = queryset.filter(created_at__gte=dt)
        return queryset

    def filter_created_before(self, queryset, _name, value):
        """Фильтрует queryset по кампаниям, созданным до указанной даты.

        Args:
            queryset (QuerySet): Исходный queryset.
            _name (str): Имя поля (не используется).
            value (str): Строка даты для фильтрации.

        Returns:
            QuerySet: Отфильтрованный queryset c кампаниями, созданными до даты.

        """
        dt = self._parse_date(value, is_after=False)
        if dt:
            queryset = queryset.filter(created_at__lte=dt)
        return queryset

    @staticmethod
    def filter_search(queryset, _name, value):
        """Фильтрует queryset по имени кампании или имени стратегии.

        Args:
            queryset (QuerySet): Исходный queryset.
            _name (str): Имя поля (не используется).
            value (str): Строка поиска.

        Returns:
            QuerySet: Отфильтрованный queryset c совпадениями по имени кампании или стратегии.

        """
        return queryset.search_by_campaign_or_strategy_name(value)

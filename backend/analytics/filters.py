"""Optional ?date_from=YYYY-MM-DD&date_to=YYYY-MM-DD filters for reports."""

from datetime import date

from rest_framework.exceptions import ValidationError


def parse_date_range(query_params):
    dates = {}

    for key in ("date_from", "date_to"):
        raw = query_params.get(key)

        if not raw:
            dates[key] = None
            continue

        try:
            dates[key] = date.fromisoformat(raw)
        except (ValueError, TypeError):
            raise ValidationError({
                key: "Use the format YYYY-MM-DD."
            })

    date_from = dates["date_from"]
    date_to = dates["date_to"]

    if date_from and date_to and date_from > date_to:
        raise ValidationError({
            "date_range": "date_from cannot be later than date_to."
        })

    return date_from, date_to


def apply_range(qs, field, date_from, date_to):
    if date_from:
        qs = qs.filter(**{f"{field}__date__gte": date_from})

    if date_to:
        qs = qs.filter(**{f"{field}__date__lte": date_to})

    return qs
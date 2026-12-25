"""Small helpers shared by the route files: paging, list responses, query values."""
from datetime import date
from math import ceil

from minihttp.errors import ValidationError
from minihttp.response import Response

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100          # protects the server from ?size=1000000


def read_paging(request):
    """(page, size) from ?page=&size=. Defaults 1 and 20; page < 1 or size outside 1-100 -> 400."""
    page = request.get_int("page", default=1, minimum=1)
    size = request.get_int("size", default=DEFAULT_PAGE_SIZE, minimum=1, maximum=MAX_PAGE_SIZE)
    return page, size


def page_response(items, total, page, size):
    """200 with the standard list shape: {"data", "count", "page", "pages", "size", "total"}."""
    return Response(200, {
        "data": [item.to_dict() for item in items],
        "count": len(items),
        "page": page,
        "pages": ceil(total / size),
        "size": size,
        "total": total,
    })


def required_user_id(request):
    """?user_id= as a positive int. Missing -> 400 (reports always need a user)."""
    user_id = request.get_int("user_id", minimum=1)
    if user_id is None:
        raise ValidationError("Query parameter 'user_id' is required")
    return user_id


def query_date(request, name):
    """?<name>=2026-12-31 as a date. Missing -> None. Not a real date -> 400."""
    value = request.query.get(name)
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValidationError(f"Query parameter '{name}' must look like 2026-12-31")

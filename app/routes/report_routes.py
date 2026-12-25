from datetime import date

from app.core.errors import ValidationError
from app.core.response import Response
from app.core.router import APIGroup
from app.database.repositories.report_repository import ReportRepository
from app.database.repositories.user_repository import UserRepository
from app.services.report_service import ReportService

group = APIGroup("/api/reports")
service = ReportService(ReportRepository(), UserRepository())


@group.get("/category-expenses")
def category_expenses(request):
    report = service.category_expenses(
        _required_user_id(request), _parse_date(request, "from"), _parse_date(request, "to"))
    return Response(200, report)


@group.get("/monthly-expenses")
def monthly_expenses(request):
    year = request.get_int("year", default=date.today().year, minimum=2000, maximum=2100)
    return Response(200, service.monthly_expenses(_required_user_id(request), year))


@group.get("/monthly-income")
def monthly_income(request):
    year = request.get_int("year", default=date.today().year, minimum=2000, maximum=2100)
    return Response(200, service.monthly_income(_required_user_id(request), year))


@group.get("/balance")
def balance(request):
    report = service.balance(
        _required_user_id(request), _parse_date(request, "from"), _parse_date(request, "to"))
    return Response(200, report)


def _required_user_id(request):
    user_id = request.get_int("user_id", minimum=1)
    if user_id is None:
        raise ValidationError("Query parameter 'user_id' is required")
    return user_id


def _parse_date(request, name):
    """'2026-12-31' -> date. Missing -> None. Bad -> 400."""
    value = request.query.get(name)
    if value is None:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValidationError(f"Query parameter '{name}' must look like 2026-12-31")

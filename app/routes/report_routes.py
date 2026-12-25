"""HTTP routes for /api/reports. All reports need ?user_id= (400 if missing, 404 if unknown)."""
from datetime import date

from minihttp.response import Response
from minihttp.router import APIGroup

from app.database.repositories.report_repository import ReportRepository
from app.database.repositories.user_repository import UserRepository
from app.routes.helpers import query_date, required_user_id
from app.services.report_service import ReportService

group = APIGroup("/api/reports")
service = ReportService(ReportRepository(), UserRepository())


def _read_year(request):
    """?year= between 2000 and 2100. Missing -> the current year."""
    return request.get_int("year", default=date.today().year, minimum=2000, maximum=2100)


@group.get("/category-expenses")
def category_expenses(request):
    """GET /api/reports/category-expenses?user_id=&from=&to= -> totals per category."""
    report = service.category_expenses(
        required_user_id(request), query_date(request, "from"), query_date(request, "to"))
    return Response(200, report)


@group.get("/monthly-expenses")
def monthly_expenses(request):
    """GET /api/reports/monthly-expenses?user_id=&year= -> 12 monthly expense totals."""
    return Response(200, service.monthly_expenses(required_user_id(request), _read_year(request)))


@group.get("/monthly-income")
def monthly_income(request):
    """GET /api/reports/monthly-income?user_id=&year= -> 12 monthly income totals."""
    return Response(200, service.monthly_income(required_user_id(request), _read_year(request)))


@group.get("/balance")
def balance(request):
    """GET /api/reports/balance?user_id=&from=&to= -> income, expense and balance."""
    report = service.balance(
        required_user_id(request), query_date(request, "from"), query_date(request, "to"))
    return Response(200, report)

"""HTTP routes for /api/incomes. Each function is a controller: read the request, call the service, reply."""
from minihttp.response import Response
from minihttp.router import APIGroup

from app.database.repositories.income_repository import IncomeRepository
from app.routes.helpers import page_response, read_paging
from app.services.income_service import IncomeService
from app.utils.dates import parse_month

group = APIGroup("/api/incomes")
service = IncomeService(IncomeRepository())


@group.get("")
def list_incomes(request):
    """GET /api/incomes?user_id=&source=&month=YYYY-MM&page=&size= -> newest first."""
    page, size = read_paging(request)
    year, month = parse_month(request.query.get("month"))
    incomes, total = service.list_incomes(
        user_id=request.get_int("user_id", minimum=1),
        source=request.query.get("source"),
        year=year,
        month=month,
        page=page,
        size=size,
    )
    return page_response(incomes, total, page, size)


@group.get("/{id:int}")
def get_income(request):
    """GET /api/incomes/{id} -> one income, or 404."""
    income = service.get_income(request.path_params["id"])
    return Response(200, income.to_dict())


@group.post("")
def create_income(request):
    """POST /api/incomes -> 201 (400 bad data or unknown user)."""
    income = service.create_income(request.json())
    return Response(201, income.to_dict())


@group.put("/{id:int}")
def update_income(request):
    """PUT /api/incomes/{id} -> 200 (404 first, then 400)."""
    income = service.update_income(request.path_params["id"], request.json())
    return Response(200, income.to_dict())


@group.delete("/{id:int}")
def delete_income(request):
    """DELETE /api/incomes/{id} -> 204 (404 if missing)."""
    service.delete_income(request.path_params["id"])
    return Response(204)

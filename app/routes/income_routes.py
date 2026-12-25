from math import ceil

from app.core.response import Response
from app.core.router import APIGroup
from app.database.repositories.income_repository import IncomeRepository
from app.services.income_service import IncomeService
from app.utils.dates import parse_month

group = APIGroup("/api/incomes")
service = IncomeService(IncomeRepository())


@group.get("")
def list_incomes(request):
    page = request.get_int("page", default=1, minimum=1)
    size = request.get_int("size", default=20, minimum=1, maximum=100)
    year, month = parse_month(request.query.get("month"))
    incomes, total = service.list_incomes(
        user_id=request.get_int("user_id", minimum=1), source=request.query.get("source"),
        year=year, month=month, page=page, size=size,
    )
    return Response(200, {
        "data": [i.to_dict() for i in incomes],
        "count": len(incomes),
        "page": page,
        "pages": ceil(total / size),
        "size": size,
        "total": total,
    })


@group.get("/{id:int}")
def get_income(request):
    income = service.get_income(request.path_params["id"])
    return Response(200, income.to_dict())


@group.post("")
def create_income(request):
    income = service.create_income(request.json())
    return Response(201, income.to_dict())


@group.put("/{id:int}")
def update_income(request):
    income = service.update_income(request.path_params["id"], request.json())
    return Response(200, income.to_dict())


@group.delete("/{id:int}")
def delete_income(request):
    service.delete_income(request.path_params["id"])
    return Response(204)

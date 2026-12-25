from datetime import date
from math import ceil

from app.core.errors import ValidationError
from app.core.response import Response
from app.core.router import APIGroup
from app.database.repositories.category_repository import CategoryRepository
from app.database.repositories.expense_repository import ExpenseRepository
from app.services.expense_service import ExpenseService

group = APIGroup("/api/expenses")
service = ExpenseService(ExpenseRepository(), CategoryRepository())


@group.get("")
def list_expenses(request):
    page = request.get_int("page", default=1, minimum=1)
    size = request.get_int("size", default=20, minimum=1, maximum=100)
    category_id = request.get_int("category_id", minimum=1)
    user_id = request.get_int("user_id", minimum=1)
    min_amount = request.get_int("min_amount", minimum=1)
    year, month = _parse_month(request.query.get("month"))
    expenses, total = service.list_expenses(
        category_id=category_id, user_id=user_id, year=year, month=month,
        min_amount=min_amount, page=page, size=size,
    )
    return Response(200, {
        "data": [e.to_dict() for e in expenses],
        "count": len(expenses),
        "page": page,
        "pages": ceil(total / size),
        "size": size,
        "total": total,
    })


@group.get("/{id:int}")
def get_expense(request):
    expense = service.get_expense(request.path_params["id"])
    return Response(200, expense.to_dict())


@group.post("")
def create_expense(request):
    expense = service.create_expense(request.json())
    return Response(201, expense.to_dict())


@group.put("/{id:int}")
def update_expense(request):
    expense = service.update_expense(request.path_params["id"], request.json())
    return Response(200, expense.to_dict())


@group.delete("/{id:int}")
def delete_expense(request):
    service.delete_expense(request.path_params["id"])
    return Response(204)


def _parse_month(value):
    """'2026-12' -> (2026, 12). Missing -> (None, None)."""
    if value is None:
        return None, None
    try:
        first_day = date.fromisoformat(value + "-01")
    except ValueError:
        raise ValidationError("Query parameter 'month' must look like 2026-12")
    return first_day.year, first_day.month
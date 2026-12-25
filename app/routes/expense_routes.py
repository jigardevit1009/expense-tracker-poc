"""HTTP routes for /api/expenses. Each function is a controller: read the request, call the service, reply."""
from minihttp.response import Response
from minihttp.router import APIGroup

from app.database.repositories.category_repository import CategoryRepository
from app.database.repositories.expense_repository import ExpenseRepository
from app.routes.helpers import page_response, read_paging
from app.services.expense_service import ExpenseService
from app.utils.dates import parse_month

group = APIGroup("/api/expenses")
service = ExpenseService(ExpenseRepository(), CategoryRepository())


@group.get("")
def list_expenses(request):
    """GET /api/expenses?user_id=&category_id=&month=YYYY-MM&min_amount=&page=&size= -> newest first."""
    page, size = read_paging(request)
    year, month = parse_month(request.query.get("month"))
    expenses, total = service.list_expenses(
        category_id=request.get_int("category_id", minimum=1),
        user_id=request.get_int("user_id", minimum=1),
        year=year,
        month=month,
        min_amount=request.get_int("min_amount", minimum=1),
        page=page,
        size=size,
    )
    return page_response(expenses, total, page, size)


@group.get("/{id:int}")
def get_expense(request):
    """GET /api/expenses/{id} -> one expense, or 404."""
    expense = service.get_expense(request.path_params["id"])
    return Response(200, expense.to_dict())


@group.post("")
def create_expense(request):
    """POST /api/expenses -> 201 (400 bad data, or a category of another user)."""
    expense = service.create_expense(request.json())
    return Response(201, expense.to_dict())


@group.put("/{id:int}")
def update_expense(request):
    """PUT /api/expenses/{id} -> 200 (404 first, then 400). The id comes from the URL, not the body."""
    expense = service.update_expense(request.path_params["id"], request.json())
    return Response(200, expense.to_dict())


@group.delete("/{id:int}")
def delete_expense(request):
    """DELETE /api/expenses/{id} -> 204 (404 if missing)."""
    service.delete_expense(request.path_params["id"])
    return Response(204)

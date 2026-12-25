"""HTTP routes for /api/users. Each function is a controller: read the request, call the service, reply."""
from minihttp.response import Response
from minihttp.router import APIGroup

from app.database.repositories.category_repository import CategoryRepository
from app.database.repositories.expense_repository import ExpenseRepository
from app.database.repositories.user_repository import UserRepository
from app.routes.helpers import page_response, read_paging
from app.services.expense_service import ExpenseService
from app.services.user_service import UserService

group = APIGroup("/api/users")
service = UserService(UserRepository())
expense_service = ExpenseService(ExpenseRepository(), CategoryRepository())


@group.get("")
def list_users(request):
    """GET /api/users?search=&page=&size= -> one page of users."""
    page, size = read_paging(request)
    users, total = service.list_users(search=request.query.get("search"), page=page, size=size)
    return page_response(users, total, page, size)


@group.get("/{id:int}")
def get_user(request):
    """GET /api/users/{id} -> one user, or 404."""
    user = service.get_user(request.path_params["id"])
    return Response(200, user.to_dict())


@group.get("/{id:int}/expenses")
def list_user_expenses(request):
    """GET /api/users/{id}/expenses?page=&size= -> that user's expenses, newest first (404 if no user)."""
    user_id = request.path_params["id"]
    service.get_user(user_id)            # raises NotFoundError (404) if the user does not exist
    page, size = read_paging(request)
    expenses, total = expense_service.list_expenses(user_id=user_id, page=page, size=size)
    return page_response(expenses, total, page, size)


@group.post("")
def create_user(request):
    """POST /api/users -> 201 with the new user (400 bad data, 409 email taken)."""
    user = service.create_user(request.json())
    return Response(201, user.to_dict())


@group.put("/{id:int}")
def update_user(request):
    """PUT /api/users/{id} -> 200 with the updated user (400, 404, 409)."""
    user = service.update_user(request.path_params["id"], request.json())
    return Response(200, user.to_dict())


@group.delete("/{id:int}")
def delete_user(request):
    """DELETE /api/users/{id} -> 204 (404 if missing)."""
    service.delete_user(request.path_params["id"])
    return Response(204)

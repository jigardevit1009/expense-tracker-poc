from math import ceil

from app.core.response import Response
from app.core.router import APIGroup
from app.database.repositories.user_repository import UserRepository
from app.routes.expense_routes import service as expense_service
from app.services.user_service import UserService

group = APIGroup("/api/users")
service = UserService(UserRepository())


@group.get("")
def list_users(request):
    page = request.get_int("page", default=1, minimum=1)
    size = request.get_int("size", default=20, minimum=1, maximum=100)
    users, total = service.list_users(search=request.query.get("search"), page=page, size=size)
    return Response(200, {
        "data": [u.to_dict() for u in users],
        "count": len(users),
        "page": page,
        "pages": ceil(total / size),
        "size": size,
        "total": total,
    })


@group.get("/{id:int}")
def get_user(request):
    user = service.get_user(request.path_params["id"])
    return Response(200, user.to_dict())


@group.get("/{id:int}/expenses")
def list_user_expenses(request):
    user_id = request.path_params["id"]
    service.get_user(user_id)  # raises NotFoundError (404) if the user does not exist
    page = request.get_int("page", default=1, minimum=1)
    size = request.get_int("size", default=20, minimum=1, maximum=100)
    expenses, total = expense_service.list_expenses(user_id=user_id, page=page, size=size)
    return Response(200, {
        "data": [e.to_dict() for e in expenses],
        "count": len(expenses),
        "page": page,
        "pages": ceil(total / size),
        "size": size,
        "total": total,
    })


@group.post("")
def create_user(request):
    user = service.create_user(request.json())
    return Response(201, user.to_dict())


@group.put("/{id:int}")
def update_user(request):
    user = service.update_user(request.path_params["id"], request.json())
    return Response(200, user.to_dict())


@group.delete("/{id:int}")
def delete_user(request):
    service.delete_user(request.path_params["id"])
    return Response(204)
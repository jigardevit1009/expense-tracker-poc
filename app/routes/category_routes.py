from math import ceil

from app.core.response import Response
from app.core.router import APIGroup
from app.database.repositories.category_repository import CategoryRepository
from app.services.category_service import CategoryService

group = APIGroup("/api/categories")
service = CategoryService(CategoryRepository())


@group.get("")
def list_categories(request):
    page = request.get_int("page", default=1, minimum=1)
    size = request.get_int("size", default=20, minimum=1, maximum=100)
    user_id = request.get_int("user_id", default=None, minimum=1)
    categories, total = service.list_categories(user_id=user_id, page=page, size=size)
    return Response(200, {
        "data": [c.to_dict() for c in categories],
        "count": len(categories),
        "page": page,
        "pages": ceil(total / size),
        "size": size,
        "total": total,
    })


@group.get("/{id:int}")
def get_category(request):
    category = service.get_category(request.path_params["id"])
    return Response(200, category.to_dict())


@group.post("")
def create_category(request):
    category = service.create_category(request.json())
    return Response(201, category.to_dict())


@group.put("/{id:int}")
def update_category(request):
    category = service.update_category(request.path_params["id"], request.json())
    return Response(200, category.to_dict())


@group.delete("/{id:int}")
def delete_category(request):
    service.delete_category(request.path_params["id"])
    return Response(204)

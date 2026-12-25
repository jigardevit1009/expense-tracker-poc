"""HTTP routes for /api/categories. Each function is a controller: read the request, call the service, reply."""
from minihttp.response import Response
from minihttp.router import APIGroup

from app.database.repositories.category_repository import CategoryRepository
from app.routes.helpers import page_response, read_paging
from app.services.category_service import CategoryService

group = APIGroup("/api/categories")
service = CategoryService(CategoryRepository())


@group.get("")
def list_categories(request):
    """GET /api/categories?user_id=&page=&size= -> one page of categories."""
    page, size = read_paging(request)
    user_id = request.get_int("user_id", default=None, minimum=1)
    categories, total = service.list_categories(user_id=user_id, page=page, size=size)
    return page_response(categories, total, page, size)


@group.get("/{id:int}")
def get_category(request):
    """GET /api/categories/{id} -> one category, or 404."""
    category = service.get_category(request.path_params["id"])
    return Response(200, category.to_dict())


@group.post("")
def create_category(request):
    """POST /api/categories -> 201 (400 bad data / unknown user, 409 duplicate name)."""
    category = service.create_category(request.json())
    return Response(201, category.to_dict())


@group.put("/{id:int}")
def update_category(request):
    """PUT /api/categories/{id} -> 200 (400, 404, 409)."""
    category = service.update_category(request.path_params["id"], request.json())
    return Response(200, category.to_dict())


@group.delete("/{id:int}")
def delete_category(request):
    """DELETE /api/categories/{id} -> 204 (404 if missing, 409 if expenses use it)."""
    service.delete_category(request.path_params["id"])
    return Response(204)

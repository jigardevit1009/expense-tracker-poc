from app.core.response import Response
from app.core.router import APIGroup

group = APIGroup("/api/hello")


@group.get("")
def hello(request):
    return Response(200, {"message": "Hello", "query": request.query})


@group.get("/{name}")
def hello_name(request):
    return Response(200, {"message": f"Hello {request.path_params['name']}"})


@group.get("/double/{n:int}")
def double(request):
    n = request.path_params["n"]
    return Response(200, {"n": n, "double": n * 2})


@group.post("")
def echo(request):
    return Response(201, {"received": request.json()})


@group.get("/add/{a:int}/{b:int}")
def add(request):
    a = request.path_params["a"]
    b = request.path_params["b"]
    return Response(200, {"a": a, "b": b, "sum": a + b})
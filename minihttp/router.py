"""Routing: match a method + path to a function (like express.Router()).

    group = APIGroup("/api/expenses")

    @group.get("/{id:int}")          # registers GET /api/expenses/<digits>
    def get_expense(request): ...

    router = Router()
    router.include(group)
"""
import re

from .errors import MethodNotAllowedError, NotFoundError

# Finds "{name}" or "{name:int}" inside a route path.
PARAM_PATTERN = re.compile(r"\{(\w+)(?::(int))?\}")


def compile_path(path):
    """Turn a route path into a regex plus converters.

    '/api/expenses/{id:int}' -> regex '^/api/expenses/(?P<id>\\d+)$' and {'id': int}.
    A plain '{name}' matches any text up to the next '/'.
    """
    converters = {}

    def replace(match):
        name, kind = match.group(1), match.group(2)
        if kind == "int":
            converters[name] = int
            return rf"(?P<{name}>\d+)"
        return rf"(?P<{name}>[^/]+)"

    regex = "^" + PARAM_PATTERN.sub(replace, path) + "$"
    return re.compile(regex), converters


class APIGroup:
    """A set of routes under one URL prefix. The decorators only register; they don't wrap."""

    def __init__(self, prefix=""):
        self.prefix = prefix.rstrip("/")
        self.routes = []                 # list of (method, path, func)

    def route(self, method, path):
        """Decorator factory: @group.route("GET", "/x") adds the function to this group."""
        def decorator(func):
            self.routes.append((method, path, func))
            return func                  # the function itself is unchanged
        return decorator

    def get(self, path=""):
        """Register a GET route."""
        return self.route("GET", path)

    def post(self, path=""):
        """Register a POST route."""
        return self.route("POST", path)

    def put(self, path=""):
        """Register a PUT route."""
        return self.route("PUT", path)

    def delete(self, path=""):
        """Register a DELETE route."""
        return self.route("DELETE", path)


class Router:
    """Holds every route and finds the one for a request. Raises 404 or 405 if none fits."""

    def __init__(self):
        self.routes = []                 # list of (method, compiled regex, converters, func)

    def add(self, method, path, func):
        """Add one route. A trailing '/' is ignored, so '/a/' and '/a' are the same."""
        regex, converters = compile_path(path.rstrip("/") or "/")
        self.routes.append((method, regex, converters, func))

    def include(self, group):
        """Add every route of an APIGroup, with the group's prefix in front."""
        for method, path, func in group.routes:
            self.add(method, group.prefix + path, func)

    def resolve(self, request):
        """Return the route function for this request and fill request.path_params.

        First match wins. If the path matches but the method doesn't -> 405 with the
        allowed methods. If nothing matches -> 404.
        """
        path = request.path.rstrip("/") or "/"
        allowed = []
        for method, regex, converters, func in self.routes:
            match = regex.match(path)
            if match is None:
                continue
            if method != request.method:
                allowed.append(method)
                continue
            params = match.groupdict()
            for name, convert in converters.items():
                params[name] = convert(params[name])      # "5" -> 5 for {id:int}
            request.path_params = params
            return func
        if allowed:
            raise MethodNotAllowedError(allowed)
        raise NotFoundError(f"No route for {request.method} {request.path}")

import re

from .errors import MethodNotAllowedError, NotFoundError

PARAM_PATTERN = re.compile(r"\{(\w+)(?::(int))?\}")


def compile_path(path):
    """'/api/expenses/{id:int}' -> regex '^/api/expenses/(?P<id>\\d+)$' + {'id': int}."""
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
    """A set of routes under one prefix, like express.Router()."""

    def __init__(self, prefix=""):
        self.prefix = prefix.rstrip("/")
        self.routes = []

    def route(self, method, path):
        def decorator(func):
            self.routes.append((method, path, func))
            return func
        return decorator

    def get(self, path=""):
        return self.route("GET", path)

    def post(self, path=""):
        return self.route("POST", path)

    def put(self, path=""):
        return self.route("PUT", path)

    def delete(self, path=""):
        return self.route("DELETE", path)


class Router:
    """Finds the function for a request. Raises 404 or 405 if none fits."""

    def __init__(self):
        self.routes = []

    def add(self, method, path, func):
        regex, converters = compile_path(path.rstrip("/") or "/")
        self.routes.append((method, regex, converters, func))

    def include(self, group):
        for method, path, func in group.routes:
            self.add(method, group.prefix + path, func)

    def resolve(self, request):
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
                params[name] = convert(params[name])
            request.path_params = params
            return func
        if allowed:
            raise MethodNotAllowedError(allowed)
        raise NotFoundError(f"No route for {request.method} {request.path}")
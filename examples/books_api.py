"""Books API: a second, unrelated app built on minihttp, to prove the framework is reusable.

It shares nothing with the Expense API except `minihttp`: no app/ imports, no database
(books live in a dict in memory). Run from the project root:

    python -m examples.books_api           demo: starts the server, sends 8 requests, prints results, stops
    python -m examples.books_api --serve   keeps running on http://127.0.0.1:8001 (try it in Postman)
"""
import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from minihttp import (APIGroup, NotFoundError, Response, Router, ValidationError,
                      make_handler)

# ---- the whole "app": data + 5 route functions --------------------------------------

books = {1: {"id": 1, "title": "Clean Code", "author": "Robert C. Martin"}}
next_id = 2
lock = threading.Lock()          # ThreadingHTTPServer runs requests in parallel threads

group = APIGroup("/api/books")


def find_book(book_id):
    """Return the book or raise 404 (the handler turns it into JSON)."""
    book = books.get(book_id)
    if book is None:
        raise NotFoundError(f"Book {book_id} not found")
    return book


def read_book(request):
    """Read and check the JSON body: title and author are required strings."""
    data = request.json()                                 # broken JSON -> 400 for free
    errors = {field: "is required" for field in ("title", "author")
              if not isinstance(data.get(field), str) or not data[field].strip()}
    if errors:
        raise ValidationError("Invalid book", details=errors)
    return {"title": data["title"].strip(), "author": data["author"].strip()}


@group.get("")
def list_books(request):
    """GET /api/books"""
    return Response(200, {"data": list(books.values()), "total": len(books)})


@group.get("/{id:int}")
def get_book(request):
    """GET /api/books/{id}"""
    return Response(200, find_book(request.path_params["id"]))


@group.post("")
def add_book(request):
    """POST /api/books"""
    global next_id
    fields = read_book(request)
    with lock:
        book = {"id": next_id, **fields}
        books[next_id] = book
        next_id += 1
    return Response(201, book)


@group.put("/{id:int}")
def update_book(request):
    """PUT /api/books/{id}"""
    book = find_book(request.path_params["id"])
    book.update(read_book(request))
    return Response(200, book)


@group.delete("/{id:int}")
def delete_book(request):
    """DELETE /api/books/{id}"""
    find_book(request.path_params["id"])
    with lock:
        del books[request.path_params["id"]]
    return Response(204)


def build_server(port):
    """Router + handler + server: the same 3 lines as app/main.py."""
    router = Router()
    router.include(group)
    return ThreadingHTTPServer(("127.0.0.1", port), make_handler(router, max_body_bytes=10_000))


# ---- demo runner (not part of the app) ---------------------------------------------

def call(base, method, path, body=None, raw=None):
    """Send one request with urllib and print status + JSON body on one line."""
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res:
            status, text = res.status, res.read().decode()
    except urllib.error.HTTPError as e:
        status, text = e.code, e.read().decode()
    print(f"{method:<6} {path:<16} -> {status}  {text}")


def run_demo():
    """Start on a free port, show the happy path and every error code, then stop."""
    server = build_server(0)                              # port 0: the OS picks a free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    print(f"Books API on {base} (built on minihttp, no app/ code)\n")

    call(base, "GET", "/api/books")
    call(base, "POST", "/api/books", {"title": "Fluent Python", "author": "Luciano Ramalho"})
    call(base, "PUT", "/api/books/2", {"title": "Fluent Python, 2nd ed.", "author": "Luciano Ramalho"})
    call(base, "GET", "/api/books/9")                            # 404
    call(base, "POST", "/api/books", {"title": ""})              # 400 + details
    call(base, "POST", "/api/books", raw=b'{"title": }')         # 400 broken JSON
    call(base, "PATCH", "/api/books/1")                          # 405 + Allow
    call(base, "DELETE", "/api/books/1")                         # 204

    server.shutdown()
    server.server_close()


def serve(port=8001):
    """Keep the server running until Ctrl+C."""
    server = build_server(port)
    print(f"Books API on http://127.0.0.1:{port}/api/books  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    serve() if "--serve" in sys.argv else run_demo()

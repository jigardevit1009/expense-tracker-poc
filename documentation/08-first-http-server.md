# 08 - First HTTP Server (`http.server`)

`python -m app.main` starts a JSON HTTP server on `http://127.0.0.1:8000` using only Python's standard library: no framework. `GET` returns app info, `POST` echoes a JSON body back with `201`.

File: [app/main.py](../app/main.py) (the temporary `HelloHandler` moves into `app/core/` with the router in Steps 9–10)

Python topics covered: `http.server`, `BaseHTTPRequestHandler`, `ThreadingHTTPServer`, method dispatch by name (`getattr`), `str` vs `bytes` (`encode` / `decode`), `json.dumps` / `json.loads`, `KeyboardInterrupt`, overriding a parent method.

---

## 1. Node.js vs Python

| Node.js (`http`) | Python (`http.server`) |
|---|---|
| `http.createServer((req, res) => ...)` | class extending `BaseHTTPRequestHandler` |
| `if (req.method === "GET")` | method named `do_GET` / `do_POST` |
| `req.url` | `self.path` (includes the query string) |
| `req.headers` | `self.headers` |
| `res.writeHead(200, {...})` | `send_response(200)` + `send_header(...)` + `end_headers()` |
| `res.end(body)` | `self.wfile.write(body_bytes)` |
| `req.on("data")` | `self.rfile.read(content_length)` |
| `server.listen(8000)` | `ThreadingHTTPServer((host, port), Handler).serve_forever()` |

**Threads vs event loop:** Node runs all requests on one thread with an event loop. `ThreadingHTTPServer` gives each request its own thread, so handler code stays plain (no `async`/`await`) and a slow request does not block others.

## 2. How a request is handled
1. The server creates a **new handler object** for each request.
2. The parent class reads the request line and headers.
3. It calls `getattr(self, "do_" + self.command)()`: `GET` → `do_GET`. No such method → **501**.
4. The return value of `do_GET` / `do_POST` is ignored: the response must be **written**.

Writing a response (order is required):
```python
body = json.dumps(data).encode("utf-8")      # str -> bytes
self.send_response(200)                       # status line
self.send_header("Content-Type", "application/json; charset=utf-8")
self.send_header("Content-Length", str(len(body)))   # bytes, measured after encoding
self.end_headers()                            # blank line
self.wfile.write(body)                        # body
```

Reading a JSON body:
```python
length = int(self.headers.get("Content-Length", 0))
body = json.loads(self.rfile.read(length).decode("utf-8"))
```
`rfile.read` needs the exact length: the connection stays open, so there is no "end" to read to.

## 3. Details worth knowing
- **Bytes vs text:** the network sends bytes. `encode` = str → bytes, `decode` = bytes → str. Node converts silently; Python makes it explicit.
- **`Content-Length` counts bytes, not characters:** `₹` is 1 character but 3 bytes.
- **`log_message` override:** request lines go through our logger (console + `logs/app.log`). The name must match exactly to override.
- **Ctrl+C** raises `KeyboardInterrupt`; we log "Shutting down" and close the socket in `finally`.
- **Restart after every change:** the server does not reload code by itself.

## Try it
```
python -m app.main
```
- Browser: `http://127.0.0.1:8000/api/expenses?page=2`
- Postman: `POST http://127.0.0.1:8000/api/expenses` with body `{"amount": "250.50", "description": "Tea ₹"}` → `201 {"received": {...}}`

## Common mistakes
| Mistake | Result | Fix |
|---|---|---|
| `return body` in `do_POST` | client gets no response | write the response |
| `Content-Length` of the parsed dict (`len(body)`) | value is the number of keys; response cut short | `len(response_bytes)` |
| No `wfile.write(...)` | headers sent, body missing | always write the body |
| `def long_message(...)` | method not overridden; default logging used | `log_message` |
| Parameter `fromate` but code uses `format` | built-in `format()` is used → `TypeError` | name it `format` |
| Unsaved file in the editor | old code still runs | Ctrl+S, then restart |

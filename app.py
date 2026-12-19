"""A guestbook: the demo app of Carrel's guestbook stack.

It answers HTTP on $PORT and keeps messages in PostgreSQL. The connection
comes from $DATABASE_URL, or else from the first ~/database-*.env file that
Carrel's database_access_update writes on the machine.
"""

import glob
import html
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

import psycopg


def database_url():
    if os.environ.get("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    for path in sorted(glob.glob(os.path.expanduser("~/database-*.env"))):
        with open(path) as f:
            for line in f:
                key, _, value = line.strip().partition("=")
                if key == "DATABASE_URL":
                    return value.strip("'\"")
    raise RuntimeError("no DATABASE_URL and no ~/database-*.env yet")


def connect():
    conn = psycopg.connect(database_url(), autocommit=True)
    conn.execute(
        "create table if not exists messages"
        " (id serial primary key, body text not null, at timestamptz default now())"
    )
    return conn


PAGE = """<!doctype html><meta charset=utf-8><title>Guestbook</title>
<meta name=viewport content="width=device-width">
<h1>Guestbook</h1>
<form method=post><input name=body maxlength=200 required> <button>Sign</button></form>
<ul>{items}</ul>"""


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, kind="text/html; charset=utf-8"):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        try:
            with connect() as conn:
                rows = conn.execute(
                    "select body from messages order by id desc limit 20"
                ).fetchall()
        except Exception as error:  # the database may still be starting
            self.send(503, f"database not ready: {html.escape(str(error))}\n", "text/plain")
            return
        items = "".join(f"<li>{html.escape(r[0])}</li>" for r in rows)
        self.send(200, PAGE.format(items=items))

    def do_POST(self):
        length = min(int(self.headers.get("Content-Length", 0)), 4096)
        body = parse_qs(self.rfile.read(length).decode()).get("body", [""])[0][:200]
        if body:
            with connect() as conn:
                conn.execute("insert into messages (body) values (%s)", (body,))
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()

#!/usr/bin/env python3
"""Serve site/ for development, under another app name.

    scripts/dev_server.py [port] [name]        (defaults: 8137, dexter-dev)

It is python3 -m http.server with two differences: the page and the manifest go out with the app's name
replaced, so a copy installed from this server sits on the home screen as "dexter-dev" beside the real
Dexter, and nothing is cached by the browser. The files on disk are not changed.
"""
import functools
import http.server
import json
import os
import re
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8137
NAME = sys.argv[2] if len(sys.argv) > 2 else 'dexter-dev'
SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')


def page():
    t = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
    t = re.sub(r'<title>[^<]*</title>', f'<title>{NAME}</title>', t, count=1)
    t = re.sub(r'(<meta name="apple-mobile-web-app-title" content=")[^"]*', lambda m: m.group(1) + NAME, t, count=1)
    return t.encode('utf-8'), 'text/html; charset=utf-8'


def manifest():
    m = json.load(open(os.path.join(SITE, 'manifest.webmanifest'), encoding='utf-8'))
    m.update(name=NAME, short_name=NAME, id=NAME)
    return json.dumps(m, ensure_ascii=False).encode('utf-8'), 'application/manifest+json'


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def do_GET(self):
        path = self.path.split('?')[0].split('#')[0]
        make = page if path in ('/', '/index.html') else manifest if path == '/manifest.webmanifest' else None
        if not make:
            return super().do_GET()
        body, kind = make()
        self.send_response(200)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    with http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Handler, directory=SITE)) as s:
        print(f'{NAME}: http://127.0.0.1:{PORT}/')
        s.serve_forever()

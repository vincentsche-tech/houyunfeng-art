import sys
import functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8900
root = sys.argv[2] if len(sys.argv) > 2 else "."

Handler = functools.partial(SimpleHTTPRequestHandler, directory=root)
ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()

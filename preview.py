#!/usr/bin/env python3
"""Look at the site before publishing:  ./preview.py  then open the address it prints."""

import http.server
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))


class Server(http.server.ThreadingHTTPServer):
    # The default of 5 drops images at random when a browser asks for many at once.
    request_queue_size = 128


for port in range(4000, 4020):
    try:
        server = Server(("127.0.0.1", port), http.server.SimpleHTTPRequestHandler)
        break
    except OSError:  # something else is using that port
        continue
else:
    raise SystemExit("Ports 4000 to 4019 are all in use.")

print("Open http://localhost:%d   (Ctrl-C to stop)" % port, flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass

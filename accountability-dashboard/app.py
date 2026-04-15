"""Daily Tracker — Personal Productivity System Demo"""
import http.server
import os
import sys

PORT = 8507
DIR = os.path.dirname(os.path.abspath(__file__))

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

if __name__ == "__main__":
    print(f"Daily Tracker running at http://localhost:{PORT}")
    with http.server.HTTPServer(("", PORT), Handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down.")

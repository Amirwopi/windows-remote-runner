import http.server
import subprocess
import urllib.parse
import os

PORT = 8080

HTML_PAGE = """<!DOCTYPE html>
<html>
<head>
    <title>ENI Web Remote</title>
    <style>
        body { background: #0f172a; color: #f8fafc; font-family: monospace; padding: 20px; }
        input, button { background: #1e293b; color: #f8fafc; border: 1px solid #334155; padding: 10px; font-size: 16px; }
        input { width: 70%; }
        button { cursor: pointer; }
        pre { background: #1e293b; padding: 15px; border: 1px solid #334155; overflow-x: auto; }
    </style>
</head>
<body>
    <h2>ENI Windows Web Remote Terminal</h2>
    <form method="POST">
        <input type="text" name="cmd" placeholder="Enter PowerShell command..." autofocus required>
        <button type="submit">Run</button>
    </form>
    <h3>Output:</h3>
    <pre>{{output}}</pre>
</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(HTML_PAGE.replace("{{output}}", "Ready.").encode("utf-8"))

    def do_POST(self):
        content_length = int(self.headers["Content-Length"])
        post_data = self.rfile.read(content_length).decode("utf-8")
        params = urllib.parse.parse_qs(post_data)
        cmd = params.get("cmd", [""])[0]

        output = ""
        try:
            res = subprocess.run(
                ["powershell", "-Command", cmd], capture_output=True, text=True, timeout=30
            )
            output = res.stdout + res.stderr
        except Exception as e:
            output = str(e)

        page = HTML_PAGE.replace("{{output}}", f"PS> {cmd}\n{output}")
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))


if __name__ == "__main__":
    server = http.server.HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"Server started on port {PORT}")
    server.serve_forever()

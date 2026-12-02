import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
MAX_PROMPT_LENGTH = 1024
MAX_REQUEST_BYTES = 16 * 1024


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        if urlsplit(self.path).path != "/api/prompt":
            self.send_json(404, {"message": "API route not found."})
            return

        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"message": "Expected an application/json request."})
            return

        try:
            content_length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self.send_json(400, {"message": "Invalid Content-Length header."})
            return

        if content_length < 0:
            self.send_json(400, {"message": "Invalid Content-Length header."})
            return

        if content_length > MAX_REQUEST_BYTES:
            self.send_json(413, {"message": "Request is too large."})
            return

        try:
            payload = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(400, {"message": "Request body must be valid UTF-8 JSON."})
            return

        if not isinstance(payload, dict) or not isinstance(payload.get("prompt"), str):
            self.send_json(400, {"message": "Request must include a string prompt."})
            return

        prompt = payload["prompt"]
        if not prompt.strip():
            self.send_json(400, {"message": "Prompt cannot be empty."})
            return

        if len(prompt) > MAX_PROMPT_LENGTH:
            self.send_json(
                400,
                {"message": f"Prompt must be {MAX_PROMPT_LENGTH} characters or fewer."},
            )
            return

        self.send_json(
            200,
            {"message": "Local stand-in received the prompt; GenieX was not contacted."},
        )

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


def main():
    with ThreadingHTTPServer(("127.0.0.1", 8000), Handler) as server:
        print("UI and local prompt stand-in available at http://127.0.0.1:8000")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping local server.")


if __name__ == "__main__":
    main()

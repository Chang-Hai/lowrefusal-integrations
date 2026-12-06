"""TLS model fixture available only inside the validation Compose network."""
import json
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KEY = "sk-lr-dify-ci-fixture"
MODELS = {"lowrefusal/deepseek-v4.1-flash", "lowrefusal/glm-5.3"}
PROMPT = "Reply with the validation marker."
ANSWER = "LOWREFUSAL-DIFY-OK"


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def reply(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def authorized(self):
        return self.headers.get("Authorization") == f"Bearer {KEY}"

    def do_GET(self):
        if self.path != "/v1/me":
            return self.reply(404, {"error": "Unexpected fixture endpoint"})
        authorized = self.authorized()
        print(f"GET /v1/me accepted={authorized}", flush=True)
        self.reply(200 if authorized else 401, {})

    def do_POST(self):
        if self.path != "/v1/chat/completions" or not self.authorized():
            return self.reply(401, {"error": "Invalid fixture request"})
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        model = data.get("model")
        if model not in MODELS or not any(
            msg["role"] == "user" and (
                msg["content"] == PROMPT
                or ("Weekly sales CSV" in msg["content"] and "2026-12-06,Mug,4,40.00" in msg["content"])
            ) for msg in data["messages"]
        ):
            return self.reply(422, {"error": "Incorrect model or prompt"})
        stream = bool(data.get("stream"))
        print(f"POST /v1/chat/completions model={model} stream={stream}", flush=True)
        response = {"id": "chatcmpl-validation", "created": 1, "model": model}
        usage = {"prompt_tokens": 9, "completion_tokens": 6, "total_tokens": 15}
        if not stream:
            return self.reply(200, {
                **response, "object": "chat.completion", "usage": usage,
                "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": ANSWER}}],
            })
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.end_headers()
        for delta, finish in [({"role": "assistant", "content": ANSWER}, None), ({}, "stop")]:
            chunk = {**response, "object": "chat.completion.chunk", "choices": [
                {"index": 0, "delta": delta, "finish_reason": finish},
            ]}
            if finish:
                chunk["usage"] = usage
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            self.wfile.flush()
        self.wfile.write(b"data: [DONE]\n\n")


if __name__ == "__main__":
    with ThreadingHTTPServer(("", 443), Fixture) as server:
        tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain("/fixture/cert.pem", "/fixture/key.pem")
        server.socket = tls.wrap_socket(server.socket, server_side=True)
        print("LowRefusal HTTPS fixture ready", flush=True)
        server.serve_forever()

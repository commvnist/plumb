"""A stand-in model for running a real host (Claude Code, Codex, Copilot CLI) with plumb installed, with no account.

A hook is mechanism: what it does depends on what the host hands it and what it prints, never on which model is
behind the session. So a host's binary, driven by a scripted model, shows whether each hook fires, what reaches the
model, and whether a held call goes through when made again, on the host as it ships.

The stand-in serves a script: a list of steps, each one model turn, either a tool call
({"call": {"name": "Write", "input": {...}}}), a freeform tool call on the Responses API ({"custom": {"name":
"apply_patch", "input": "text"}}), or a final reply ({"say": "text"}). It answers the Anthropic Messages
API (/v1/messages, streamed or not) and the OpenAI Responses API (/v1/responses, streamed), and keeps every request
body it was sent, in order, so a test reads what the host delivered to the model. A request that offers no tools (a
host's title or summary call) is answered "ok" and takes no step. Past the script's end every turn says "done".

Usage, from a test: `with StandIn(steps) as s:` then point the host at `s.url`; `s.requests` holds each body.
`StandIn(steps, input_tokens=n)` reports n input tokens on each Messages answer, so a host that compacts past a
share of its window (Claude Code's CLAUDE_AUTOCOMPACT_PCT_OVERRIDE) compacts within one run.
"""
import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class StandIn:
    def __init__(self, steps, input_tokens=1):
        self.steps = list(steps)
        self.input_tokens = input_tokens
        self.requests = []
        self.taken = 0
        self.lock = threading.Lock()
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                self._json({"data": [], "object": "list"})

            def do_HEAD(self):
                self.send_response(200)
                self.end_headers()

            def do_POST(self):
                size = int(self.headers.get("content-length") or 0)
                raw = self.rfile.read(size) if size else b"{}"
                try:
                    body = json.loads(raw or b"{}")
                except ValueError:
                    body = {}
                if self.path.split("?")[0].endswith("/count_tokens"):
                    self._json({"input_tokens": 10})
                    return
                step = stand_in._next(self.path, body)
                if self.path.split("?")[0].endswith("/responses"):
                    self._responses(body, step)
                elif self.path.split("?")[0].endswith("/chat/completions"):
                    self._chat(body, step)
                else:
                    self._messages(body, step)

            def _json(self, data):
                out = json.dumps(data).encode()
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

            def _sse(self, events):
                self.send_response(200)
                self.send_header("content-type", "text/event-stream")
                self.send_header("cache-control", "no-cache")
                self.end_headers()
                for name, data in events:
                    self.wfile.write(f"event: {name}\ndata: {json.dumps(data)}\n\n".encode())
                self.wfile.flush()

            def _messages(self, body, step):
                model = body.get("model", "stand-in")
                if "call" in step:
                    block = {"type": "tool_use", "id": "toolu_" + uuid.uuid4().hex[:20], "name": step["call"]["name"],
                             "input": step["call"].get("input", {})}
                    stop = "tool_use"
                else:
                    block = {"type": "text", "text": step["say"]}
                    stop = "end_turn"
                usage = {"input_tokens": stand_in.input_tokens, "output_tokens": 1}
                if not body.get("stream"):
                    self._json({"id": "msg_" + uuid.uuid4().hex[:20], "type": "message", "role": "assistant",
                                "model": model, "content": [block], "stop_reason": stop, "stop_sequence": None,
                                "usage": usage})
                    return
                events = [("message_start", {"type": "message_start", "message": {
                    "id": "msg_" + uuid.uuid4().hex[:20], "type": "message", "role": "assistant", "model": model,
                    "content": [], "stop_reason": None, "stop_sequence": None, "usage": usage}})]
                if block["type"] == "text":
                    events += [("content_block_start", {"type": "content_block_start", "index": 0,
                                                        "content_block": {"type": "text", "text": ""}}),
                               ("content_block_delta", {"type": "content_block_delta", "index": 0,
                                                        "delta": {"type": "text_delta", "text": block["text"]}})]
                else:
                    events += [("content_block_start", {"type": "content_block_start", "index": 0, "content_block": {
                                   "type": "tool_use", "id": block["id"], "name": block["name"], "input": {}}}),
                               ("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": {
                                   "type": "input_json_delta", "partial_json": json.dumps(block["input"])}})]
                events += [("content_block_stop", {"type": "content_block_stop", "index": 0}),
                           ("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop,
                                                                                 "stop_sequence": None},
                                              "usage": {"output_tokens": 1}}),
                           ("message_stop", {"type": "message_stop"})]
                self._sse(events)

            def _responses(self, body, step):
                rid = "resp_" + uuid.uuid4().hex[:20]
                if "custom" in step:
                    # A freeform tool (Codex's apply_patch): its input is text, not JSON arguments.
                    item = {"type": "custom_tool_call", "id": "ctc_" + uuid.uuid4().hex[:20],
                            "call_id": "call_" + uuid.uuid4().hex[:20], "name": step["custom"]["name"],
                            "input": step["custom"]["input"], "status": "completed"}
                elif "call" in step:
                    args = step["call"].get("input", {})
                    item = {"type": "function_call", "id": "fc_" + uuid.uuid4().hex[:20],
                            "call_id": "call_" + uuid.uuid4().hex[:20], "name": step["call"]["name"],
                            "arguments": args if isinstance(args, str) else json.dumps(args), "status": "completed"}
                else:
                    item = {"type": "message", "id": "msg_" + uuid.uuid4().hex[:20], "role": "assistant",
                            "status": "completed",
                            "content": [{"type": "output_text", "text": step["say"], "annotations": []}]}
                usage = {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2,
                         "input_tokens_details": {"cached_tokens": 0}, "output_tokens_details": {"reasoning_tokens": 0}}
                base = {"id": rid, "object": "response", "model": body.get("model", "stand-in"), "output": []}
                events = [("response.created", {"type": "response.created", "response": {**base, "status": "in_progress"}}),
                          ("response.output_item.added", {"type": "response.output_item.added", "output_index": 0,
                                                          "item": item}),
                          ("response.output_item.done", {"type": "response.output_item.done", "output_index": 0,
                                                         "item": item}),
                          ("response.completed", {"type": "response.completed", "response": {
                              **base, "status": "completed", "output": [item], "usage": usage}})]
                self._sse(events)

            def _chat(self, body, step):
                if "call" in step:
                    args = step["call"].get("input", {})
                    message = {"role": "assistant", "content": None, "tool_calls": [{
                        "id": "call_" + uuid.uuid4().hex[:20], "type": "function", "function": {
                            "name": step["call"]["name"], "arguments": args if isinstance(args, str) else json.dumps(args)}}]}
                    finish = "tool_calls"
                else:
                    message = {"role": "assistant", "content": step["say"]}
                    finish = "stop"
                data = {"id": "chatcmpl-" + uuid.uuid4().hex[:20], "object": "chat.completion", "created": 0,
                        "model": body.get("model", "stand-in"),
                        "choices": [{"index": 0, "message": message, "finish_reason": finish}],
                        "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}}
                if not body.get("stream"):
                    self._json(data)
                    return
                delta = dict(message)
                if "tool_calls" in delta:
                    delta["tool_calls"] = [dict(delta["tool_calls"][0], index=0)]
                chunk = {"id": data["id"], "object": "chat.completion.chunk", "created": 0, "model": data["model"],
                         "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]}
                self.send_response(200)
                self.send_header("content-type", "text/event-stream")
                self.end_headers()
                self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())
                self.wfile.write(b"data: [DONE]\n\n")
                self.wfile.flush()

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"

    def _next(self, path, body):
        with self.lock:
            self.requests.append({"path": path, "body": body})
            if not body.get("tools"):
                return {"say": "ok"}
            if self.taken < len(self.steps):
                self.taken += 1
                return self.steps[self.taken - 1]
            return {"say": "done"}

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()

    def delivered(self):
        """Everything the host sent the model, as one string, for a test to search."""
        return "\n".join(json.dumps(r["body"], ensure_ascii=False) for r in self.requests)

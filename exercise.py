#!/usr/bin/env python3
"""Exercise for part 6: does a client that did not subscribe hear about changes?

Runs step6 twice. Once the client sends resources/subscribe for desk://waiting
and then admits one person; once it only admits one person. The script counts
the notifications/resources/updated messages the client receives each time.
The server code is the same both times.

usage: python3 exercise.py      (needs dart on PATH)
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "desk-state.json")


class Stdio:
    """The smallest MCP client: one JSON-RPC message per line over stdin/stdout.
    Messages without an id (notifications) are kept in `notifications`."""

    def __init__(self, args):
        self.p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True)
        self.next_id = 1
        self.notifications = []
        self.request("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "exercise", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def request(self, method, params):
        rid = self.next_id
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        for line in self.p.stdout:
            msg = json.loads(line)
            if "id" not in msg:
                self.notifications.append(msg)
            elif msg["id"] == rid:
                if "error" in msg:
                    sys.exit(f"{method}: {msg['error']}")
                return msg["result"]
        sys.exit(f"{method}: the server closed before answering")

    def close(self):
        self.p.stdin.close()
        # Anything still on the wire arrives before the process ends.
        for line in self.p.stdout:
            msg = json.loads(line)
            if "id" not in msg:
                self.notifications.append(msg)
        self.p.wait(timeout=10)


def run(subscribe):
    if os.path.exists(STATE):
        os.remove(STATE)
    c = Stdio(["dart", "run", os.path.join(HERE, "bin", "step6.dart")])
    if subscribe:
        c.request("resources/subscribe", {"uri": "desk://waiting"})
    c.request("tools/call", {"name": "desk.admit", "arguments": {"count": 1}})
    c.close()
    if os.path.exists(STATE):
        os.remove(STATE)
    return sum(1 for n in c.notifications if n.get("method") == "notifications/resources/updated")


def main():
    subprocess.run(["dart", "pub", "get"], cwd=HERE, stdout=subprocess.DEVNULL, check=True)
    print("step6, admit 1, with and without resources/subscribe")
    print(f"subscribed:     resources/updated received = {run(True)}")
    print(f"not subscribed: resources/updated received = {run(False)}")


if __name__ == "__main__":
    main()

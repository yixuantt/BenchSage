"""Read JSONL without mixing buffered text reads with OS readiness."""

import json
import os
import selectors


class JsonLines:
    def __init__(self, pipe):
        self.pipe = pipe
        self.pending = bytearray()
        self.selector = selectors.DefaultSelector()
        self.selector.register(pipe, selectors.EVENT_READ)

    def read(self, timeout=0.25):
        # A single pipe read may contain several complete events. Drain these
        # before waiting for new OS bytes, including the final turn event.
        if b"\n" not in self.pending:
            if not self.selector.select(timeout):
                return None
            chunk = os.read(self.pipe.fileno(), 65536)
            if not chunk:
                raise EOFError("Codex app-server closed stdout")
            self.pending.extend(chunk)
        if b"\n" not in self.pending:
            return None
        line, _, remaining = self.pending.partition(b"\n")
        self.pending = bytearray(remaining)
        return json.loads(line)

    def close(self):
        self.selector.close()

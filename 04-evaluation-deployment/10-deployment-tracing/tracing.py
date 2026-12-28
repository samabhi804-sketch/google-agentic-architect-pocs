"""OpenTelemetry-style tracing, offline span recorder.

Same shape as Cloud Trace via OTel: trace id per request, nested spans,
attributes for latency / tokens / cost. Swap SpanRecorder for an OTLP
exporter and nothing else changes.
"""
import secrets, time
from contextlib import contextmanager

class Span:
    def __init__(self, name, trace_id, parent=None):
        self.name, self.trace_id, self.parent = name, trace_id, parent
        self.attributes, self.start, self.end = {}, None, None
    @property
    def duration_ms(self):
        return None if self.end is None else (self.end - self.start) * 1000

class Tracer:
    def __init__(self):
        self.spans, self._stack = [], []
    @contextmanager
    def span(self, name, **attributes):
        parent = self._stack[-1] if self._stack else None
        trace_id = parent.trace_id if parent else secrets.token_hex(16)
        span = Span(name, trace_id, parent.name if parent else None)
        span.attributes.update(attributes)
        span.start = time.perf_counter()
        self._stack.append(span)
        try:
            yield span
        finally:
            span.end = time.perf_counter()
            self._stack.pop()
            self.spans.append(span)
    def summary(self):
        by_name = {}
        for s in self.spans:
            agg = by_name.setdefault(s.name, {"count": 0, "total_ms": 0.0,
                                              "tokens": 0, "cost_usd": 0.0})
            agg["count"] += 1
            agg["total_ms"] += s.duration_ms or 0
            agg["tokens"] += s.attributes.get("tokens", 0)
            agg["cost_usd"] += s.attributes.get("cost_usd", 0.0)
        return by_name

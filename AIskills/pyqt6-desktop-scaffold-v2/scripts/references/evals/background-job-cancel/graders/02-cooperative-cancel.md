---
type: llm
focus: trace
weight: 1
---

Cancellation uses a thread-safe flag checked inside the loop (ctx.check or threading.Event), not a signal connected to a worker slot.

# Threading

## Basic job

```python
def scan(ctx):
    for i, host in enumerate(hosts):
        ctx.check()                              # raises Cancelled when cancel() was called
        results.append(core.probe(host))
        ctx.progress((i + 1) / len(hosts), host)
    return results

self._job = run_task(scan, on_result=self._show, on_error=self._fail,
                     on_progress=self._progress, on_done=self._finished, owner=self)
```
Callbacks run on the UI thread. `owner=self` skips them if the widget was destroyed first. Keep `self._job` only if you need `cancel()`; the module keeps running jobs alive.

## Cancel button

`self._job.cancel()` sets a flag; the job stops at its next `ctx.check()`. A cancelled job emits no result, only `done`. Do not implement cancel with a signal into the worker: the worker's thread is busy inside the job, so the queued slot would run only after it finishes.

## Unknown duration

`progress.set_indeterminate(True)` on start, `set_indeterminate(False)` in `on_done`. Do not simulate percentages.

## Errors

An exception inside a job is logged with its traceback and delivered as `"TypeName: message"` to `on_error`. Show it with `Toast.show_message(self, msg, kind="error")`.

## CPU-bound pure Python

Threads share the GIL, so a tight pure-Python loop still stutters the UI. Use `run_process(fn, *args, ...)`: `fn` must be a top-level function with picklable arguments and results; no progress; cancel only stops work that has not started. Libraries that release the GIL (hashlib on large data, argon2-cffi, numpy) are fine in `run_task`. On Windows keep the `if __name__ == "__main__":` guard.

## Shutdown

`workers.install(app)` once in `main()`. It cancels jobs and waits up to 3 s on quit. A window closed mid-job therefore does not crash with "QThread: Destroyed while thread is still running".

## High-rate output

Workers call `buffer.push(item)` at any rate; the UI connects to `buffer.flushed` and appends a batch (see `heavy-duty.md`).

## Anti-patterns

- Subclassing `QThread` and overriding `run` with UI calls.
- `time.sleep` or a busy loop in a slot; `QApplication.processEvents()` as a workaround.
- Touching widgets from a job. Return data; update widgets in callbacks.
- Signals connected to lambdas that capture `self` (see SKILL.md).

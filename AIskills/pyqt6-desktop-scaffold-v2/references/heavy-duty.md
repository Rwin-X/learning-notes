# Heavy-duty (tier L)

## Large and live tables

```python
view, model, proxy = build_table(columns, max_rows=50_000, dynamic=False)
buffer = BatchBuffer(interval_ms=100)
buffer.flushed.connect(model.append_rows)          # one insert per batch, not per event
search.textChanged.connect(proxy.set_query)
```
- `max_rows` trims from the top in the same batch, so memory stays bounded.
- `dynamic=False` stops re-sorting on every insert; call `proxy.invalidate()` from a 500 ms `QTimer` if sorted live data matters.
- Fixed row height (the default in `build_table`) is the biggest speed factor. Avoid `ResizeToContents` on big models.
- Format in `Column.fmt`, not by pre-formatting rows; sorting uses the raw value.
- For per-row actions use a delegate or a selection handler, never one widget per row.

## Rates and redraws

Aim for one UI update per 50-100 ms regardless of input rate. Coalesce with `BatchBuffer`; update `StatTile`/`SparkLine` from a timer reading the latest value.

## Work distribution

I/O and C-extension work: `run_task`. Pure-Python CPU work: `run_process`. Long-lived engines (capture, monitor): a worker thread owned by `core/`, publishing through `EventHub`, bridged by `QtBridge`; stop it from `workers.install` shutdown or `app.aboutToQuit`.

## Logging and failures

- Use `logging` in `core/`; one `RotatingFileHandler` configured in `main.py`.
- Install `sys.excepthook` that logs and shows `dialogs.info(window, "Unexpected error", msg)`. Exceptions inside Qt slots otherwise print and may abort.
- Jobs already convert exceptions to `on_error`; surface them, do not swallow them.

## Multiple windows

Create secondary `FramelessWindow`s as top-level objects owned by the main window (keep a reference). Share state through `core/`, not by reaching into other windows.

## Secrets (password managers, security tools)

- `PasswordField` for input; `copy_secret` clears the clipboard after 15 s if unchanged.
- Never write secrets to logs, settings or screenshots. Python `bytes` and `str` cannot be reliably wiped; keep secrets in memory only as long as needed, use `bytearray` where you control the buffer.
- Optional, Windows 10 2004+ and unverified here: exclude a window from screen capture with `ctypes.windll.user32.SetWindowDisplayAffinity(int(win.winId()), 0x11)`.

## Packaging

Call `multiprocessing.freeze_support()` first in `main()` when freezing an app that uses `run_process`. The theme's two glyph images are generated at runtime, so there is nothing to bundle for them. Test the frozen build on a clean machine; this skill could not.

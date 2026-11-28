# Architecture

## Layouts

Tier S / M (flat core):
```
src/app_name/
  __init__.py
  main.py              # entry point
  core/                # pure Python, no Qt
    __init__.py
    logic.py
  ui/                  # installed kit + your views
    theme.py icons.py frameless.py ...
    main_window.py
tests/
```
Tier L adds `core/events.py` (copied by the installer), `ui/bridge.py`, and usually splits `core/` into `core/services/` (I/O, engines) and `core/models.py` (dataclasses).

## Contract

- `core/` imports only the standard library and third-party non-GUI packages.
- `ui/` imports `core/`, never the reverse.
- Anything that needs `QObject`, signals or threads lives in `ui/` (workers, bridge, adapters).
- Core functions take plain arguments and return plain values or raise. A job is `lambda ctx: core.do(args)`; cooperative cancel means passing a callable such as `ctx.check` into core as `should_stop` when needed.

## Entry point

```python
import sys
from PyQt6.QtWidgets import QApplication
from .ui import theme, workers
from .ui.main_window import MainWindow

def main() -> int:
    app = QApplication(sys.argv)
    theme.apply_theme(app)
    workers.install(app)
    window = MainWindow()
    window.show()
    return app.exec()

if __name__ == "__main__":  # required on Windows when using run_process (spawn)
    sys.exit(main())
```

## Event stream (tier L)

```python
hub = EventHub()                                    # core/events.py, no Qt
engine = Engine(hub)                                # engine calls hub.emit("packet", row) from any thread
bridge = QtBridge(hub, ["packet", "status"])        # ui/bridge.py
bridge.on("status", window.show_status)             # runs on the UI thread
```
For high rates push into a `BatchBuffer` from the subscriber instead of updating widgets per event.

## PySide6 port

| PyQt6 | PySide6 |
|---|---|
| `from PyQt6...` | `from PySide6...` |
| `pyqtSignal`, `pyqtSlot` | `Signal`, `Slot` |
| `from PyQt6 import sip; sip.isdeleted(o)` | `from shiboken6 import isValid` (inverted) |
| `QAction` in `QtGui` | same |
| `app.exec()` | same |

Apply with search and replace in `ui/`, then run the tests. The license note in SKILL.md explains why this matters.

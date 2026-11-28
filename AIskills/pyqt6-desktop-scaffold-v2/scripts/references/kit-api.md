# Kit API (signatures only)

All modules import relatively: `from .ui.widgets import Card` inside the package, or `from app_name.ui.widgets import Card`.

## theme.py
Constants: `BG_BASE BG_ELEVATED BG_HOVER BG_SUNKEN BORDER TEXT_PRIMARY TEXT_SECONDARY TEXT_TERTIARY ACCENT DANGER RADIUS RADIUS_SMALL TITLE_BAR_HEIGHT FONT_UI FONT_MONO`.
`apply_theme(app)`: Fusion style, dark palette, stylesheet. Call once. `build_stylesheet()`, `build_palette()`.
Change the accent or palette here only. QSS roles by objectName: `QLabel#heading|secondary|tertiary|mono|statValue`, `QPushButton#primary|danger`, `QFrame#card|sunken|toast`.

## icons.py
`IconButton(name, *, size=32, icon_size=16, tooltip="", checkable=False, danger=False)`: signals as `QAbstractButton`; `set_icon_name(name)`.
`make_icon(name, size=18) -> QIcon` (normal, hover, disabled, checked). `icon_pixmap(name, color, size) -> QPixmap`. `paint_icon(painter, name, rect, color, stroke=1.8)`.
Names: alert check chevron_down chevron_left chevron_right chevron_up close copy dot download edit eye eye_off file folder info lock maximize menu minimize minus pause play plus refresh restore search settings shield stop trash upload.
Add an icon: register a function with `@_reg("name")` drawing in a 24x24 space (see existing ones).

## frameless.py
`FramelessWindow(title="", *, resizable=True)`: `.title_bar`, `.body_layout`, `set_content(widget)`, `toggle_maximize()`. `TitleBar.left` is an empty `QHBoxLayout` for an app icon or menu button. `repolish(widget)`.

## widgets.py
`Card(padding=(16,14,16,14), spacing=10)` with `.body` (QVBoxLayout). `ElidedLabel(text)`. `Toggle(checked=False)` (QAbstractButton). `ProgressLine(height=3)`: `set_value(0..1)`, `set_indeterminate(on=True)`. `SidebarNav(width=190)`: `add_item(key, icon, text)`, `set_current(key, emit=True)`, `current()`, signal `changed(str)`. `EmptyState(icon, title, hint="")`: `set_action(text, callback)`. `StatTile(caption, value)`: `set_value(text)`. `SparkLine(capacity=60)`: `push(v)`, `clear()`. `SearchField(placeholder)`. `PasswordField(placeholder)`. `Toast.show_message(widget, text, kind="info"|"error", ms=2500)`. `copy_secret(text, clear_after_ms=15000)`.

## dialogs.py
`Dialog(parent, title, width=420)`: `add_content(widget)`, `add_button(text, role="" | "primary" | "danger", on_click=None, default=False)`; use `exec()`.
`confirm(parent, title, text, ok="Confirm", cancel="Cancel", danger=False) -> bool`. `info(parent, title, text)`. `prompt(parent, title, label, text="", password=False) -> str | None`.

## settings.py
`Settings(app_name, org=None, path=None)`: `get(key, default, type_)`, `set(key, value)`, `remove(key)`, `save_geometry(window)`, `restore_geometry(window) -> bool`. Pass `type_` for bool, int or float.

## workers.py
`run_task(fn(ctx), on_result, on_error, on_progress, on_done, owner) -> TaskHandle` (`cancel()`, signals `progress result error done`). `ctx.progress(fraction, message)`, `ctx.check()`, `ctx.cancelled`.
`run_process(fn, *args, on_result, on_error, on_done, owner)`: top-level picklable function, no progress.
`BatchBuffer(interval_ms=100)`: `push(item)` from any thread, signal `flushed(list)`.
`cancel_all()`, `shutdown(timeout_ms=3000)`, `install(app)`.

## models.py (tier L)
`Column(key, title, width=None, right=False, mono=False, fmt=None)`. `RowTableModel(columns, rows=(), max_rows=None)`: `set_rows`, `append_rows(list)`, `clear`, `row_at(i)`. `FilterSortProxy(model, dynamic=True)`: `set_query(text)`. `build_table(columns, max_rows=None, dynamic=True, row_height=30) -> (view, model, proxy)`.

## bridge.py (tier L) and core/events.py
`EventHub.subscribe(name, cb) -> unsubscribe`, `emit(name, *args)`. `QtBridge(hub, names)`: `on(name, slot)`, signal `event(name, args)`, `close()`.

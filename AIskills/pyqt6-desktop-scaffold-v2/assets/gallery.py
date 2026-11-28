"""Visual gallery of the kit. Preview the look without writing app code:
    python scripts/shot.py gallery:build_overview out.png --path assets
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSlider,
    QStackedWidget, QVBoxLayout, QWidget,
)

from kit import theme
from kit.frameless import FramelessWindow
from kit.icons import ICON_NAMES, IconButton
from kit.models import Column, build_table
from kit.widgets import (
    Card, EmptyState, PasswordField, ProgressLine, SearchField, SidebarNav, SparkLine, StatTile, Toggle,
)


def _heading(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("heading")
    return label


def _page_overview() -> QWidget:
    page = QWidget()
    col = QVBoxLayout(page)
    col.setContentsMargins(24, 20, 24, 20)
    col.setSpacing(16)
    col.addWidget(_heading("Overview"))
    tiles = QHBoxLayout()
    tiles.setSpacing(12)
    for caption, value in (("Packets / s", "12,408"), ("Active hosts", "37"), ("Alerts", "2")):
        tiles.addWidget(StatTile(caption, value))
    col.addLayout(tiles)
    card = Card()
    row = QHBoxLayout()
    title = QLabel("Throughput")
    title.setObjectName("secondary")
    row.addWidget(title)
    row.addStretch(1)
    row.addWidget(IconButton("refresh", tooltip="Refresh"))
    card.body.addLayout(row)
    spark = SparkLine(40)
    for i in range(40):
        spark.push((i * 7) % 23 + (i % 5) * 3)
    spark.setMinimumHeight(70)
    card.body.addWidget(spark)
    bar = ProgressLine()
    bar.set_value(0.62)
    card.body.addWidget(bar)
    col.addWidget(card)
    toggles = Card()
    for text, on in (("Capture on start", True), ("Resolve hostnames", False)):
        line = QHBoxLayout()
        line.addWidget(QLabel(text))
        line.addStretch(1)
        line.addWidget(Toggle(on))
        toggles.body.addLayout(line)
    col.addWidget(toggles)
    col.addStretch(1)
    return page


def _page_table() -> QWidget:
    page = QWidget()
    col = QVBoxLayout(page)
    col.setContentsMargins(24, 20, 24, 20)
    col.setSpacing(12)
    col.addWidget(_heading("Hosts"))
    search = SearchField("Filter hosts")
    col.addWidget(search)
    cols = [Column("ip", "Address", 150, mono=True), Column("name", "Name", 160),
            Column("port", "Open ports", 100, right=True), Column("rtt", "RTT", 90, right=True, fmt=lambda v: f"{v:.1f} ms")]
    view, model, proxy = build_table(cols)
    model.set_rows([{"ip": f"10.0.0.{i}", "name": f"host-{i:02d}", "port": (i * 3) % 9, "rtt": 0.8 + i * 0.37} for i in range(1, 40)])
    search.textChanged.connect(proxy.set_query)
    col.addWidget(view, 1)
    return page


def _page_forms() -> QWidget:
    page = QWidget()
    col = QVBoxLayout(page)
    col.setContentsMargins(24, 20, 24, 20)
    col.setSpacing(12)
    col.addWidget(_heading("Forms"))
    col.addWidget(QLineEdit("Plain input"))
    col.addWidget(PasswordField())
    combo = QComboBox()
    combo.addItems(["TCP", "UDP", "ICMP"])
    col.addWidget(combo)
    box = QCheckBox("Enable logging")
    box.setChecked(True)
    col.addWidget(box)
    slider = QSlider(Qt.Orientation.Horizontal)
    slider.setValue(40)
    col.addWidget(slider)
    buttons = QHBoxLayout()
    for text, role in (("Cancel", ""), ("Run scan", "primary"), ("Delete", "danger")):
        btn = QPushButton(text)
        if role:
            btn.setObjectName(role)
        buttons.addWidget(btn)
    buttons.addStretch(1)
    col.addLayout(buttons)
    empty = EmptyState("folder", "No results", "Run a scan to see hosts here.")
    empty.set_action("Run scan", lambda: None)
    col.addWidget(empty, 1)
    return page


def _page_icons() -> QWidget:
    page = QWidget()
    grid = QGridLayout(page)
    grid.setContentsMargins(24, 20, 24, 20)
    for i, name in enumerate(ICON_NAMES):
        cell = QVBoxLayout()
        cell.addWidget(IconButton(name, size=40, icon_size=22, tooltip=name), 0, Qt.AlignmentFlag.AlignCenter)
        cap = QLabel(name)
        cap.setObjectName("tertiary")
        cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cell.addWidget(cap)
        host = QWidget()
        host.setLayout(cell)
        grid.addWidget(host, i // 6, i % 6)
    return page


def build(start: str = "overview") -> FramelessWindow:
    app = QApplication.instance()
    if app is not None and not app.styleSheet():
        theme.apply_theme(app)  # lets scripts/shot.py render the gallery without --theme
    win = FramelessWindow("Kit gallery")
    shell = QHBoxLayout()
    shell.setContentsMargins(0, 0, 0, 0)
    shell.setSpacing(0)
    nav = SidebarNav()
    stack = QStackedWidget()
    pages = {"overview": _page_overview, "table": _page_table, "forms": _page_forms, "icons": _page_icons}
    index = {}
    for key, icon, text in (("overview", "shield", "Overview"), ("table", "menu", "Hosts"),
                            ("forms", "settings", "Forms"), ("icons", "search", "Icons")):
        nav.add_item(key, icon, text)
        index[key] = stack.addWidget(pages[key]())
    nav.changed.connect(lambda k: stack.setCurrentIndex(index[k]))
    divider = QWidget()
    divider.setFixedWidth(1)
    divider.setStyleSheet(f"background-color: {theme.BORDER};")
    shell.addWidget(nav)
    shell.addWidget(divider)
    shell.addWidget(stack, 1)
    host = QWidget()
    host.setLayout(shell)
    win.set_content(host)
    nav.set_current(start)
    return win


def build_overview(): return build("overview")
def build_table_page(): return build("table")
def build_forms(): return build("forms")
def build_icons(): return build("icons")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    theme.apply_theme(app)
    window = build()
    window.show()
    sys.exit(app.exec())

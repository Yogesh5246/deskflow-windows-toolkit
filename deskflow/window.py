"""Main window and user interface for DeskFlow."""

from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QApplication,
    QColorDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from deskflow.tools.clipboard import ClipboardHistory
from deskflow.tools.rename import plan_renames


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("DeskFlow")
        self.resize(900, 620)
        self.setMinimumSize(720, 480)
        self._folder: Path | None = None
        self._rename_plan: list[tuple[str, str]] = []
        self._clipboard = ClipboardHistory(20)
        self._last_clipboard = ""

        self._build_ui()
        self._apply_style()

        self._clipboard_timer = QTimer(self)
        self._clipboard_timer.timeout.connect(self._poll_clipboard)
        self._clipboard_timer.start(900)

    def _build_ui(self) -> None:
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("DeskFlow")
        title.setObjectName("title")
        subtitle = QLabel("Small tools. Less busywork.")
        subtitle.setObjectName("muted")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()
        header.addWidget(QLabel("LOCAL WORKSPACE"))
        layout.addLayout(header)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._make_home_tab(), "Overview")
        self.tabs.addTab(self._make_rename_tab(), "Batch rename")
        self.tabs.addTab(self._make_color_tab(), "Color picker")
        self.tabs.addTab(self._make_clipboard_tab(), "Clipboard")
        layout.addWidget(self.tabs)
        self.setCentralWidget(root)

    def _make_home_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(14)
        intro = QLabel("Your everyday desktop utilities, in one place.")
        intro.setObjectName("section")
        layout.addWidget(intro)

        cards = [
            ("01  Batch rename", "Preview filename changes before applying them."),
            ("02  Color picker", "Choose a color and copy its HEX or RGB value."),
            ("03  Clipboard", "Keep a short list of copied text during this session."),
        ]
        for heading, detail in cards:
            card = QWidget()
            card.setObjectName("card")
            box = QVBoxLayout(card)
            label = QLabel(heading)
            label.setObjectName("cardTitle")
            body = QLabel(detail)
            body.setObjectName("muted")
            box.addWidget(label)
            box.addWidget(body)
            layout.addWidget(card)

        layout.addStretch()
        note = QLabel("DeskFlow runs locally. Clipboard history is cleared when the app closes.")
        note.setObjectName("muted")
        layout.addWidget(note)
        return page

    def _make_rename_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        top = QHBoxLayout()
        self.folder_label = QLabel("No folder selected")
        self.folder_label.setObjectName("muted")
        choose = QPushButton("Choose folder")
        choose.clicked.connect(self._choose_folder)
        top.addWidget(self.folder_label, 1)
        top.addWidget(choose)
        layout.addLayout(top)

        form = QFormLayout()
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Text to find (optional)")
        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Replacement")
        self.prefix_input = QLineEdit()
        self.prefix_input.setPlaceholderText("e.g. project_")
        self.suffix_input = QLineEdit()
        self.suffix_input.setPlaceholderText("e.g. _final")
        self.number_start = QSpinBox()
        self.number_start.setRange(0, 999999)
        self.number_start.setSpecialValueText("Off")
        self.number_width = QSpinBox()
        self.number_width.setRange(1, 6)
        self.number_width.setValue(2)
        form.addRow("Find", self.find_input)
        form.addRow("Replace with", self.replace_input)
        form.addRow("Prefix", self.prefix_input)
        form.addRow("Suffix", self.suffix_input)
        form.addRow("Number from (0 = off)", self.number_start)
        form.addRow("Number width", self.number_width)
        layout.addLayout(form)

        self.rename_table = QTableWidget(0, 2)
        self.rename_table.setHorizontalHeaderLabels(["Current name", "New name"])
        self.rename_table.horizontalHeader().setStretchLastSection(True)
        self.rename_table.setAlternatingRowColors(True)
        layout.addWidget(self.rename_table)

        actions = QHBoxLayout()
        preview = QPushButton("Preview changes")
        preview.clicked.connect(self._preview_renames)
        apply = QPushButton("Apply rename")
        apply.setObjectName("primary")
        apply.clicked.connect(self._apply_renames)
        actions.addStretch()
        actions.addWidget(preview)
        actions.addWidget(apply)
        layout.addLayout(actions)
        return page

    def _make_color_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Pick a color for a design, document, or project."))
        self.color_swatch = QLabel("#4F7CAC")
        self.color_swatch.setObjectName("swatch")
        self.color_swatch.setMinimumHeight(130)
        self.color_swatch.setStyleSheet("background: #4F7CAC; color: white;")
        layout.addWidget(self.color_swatch)
        self.hex_value = QLineEdit("#4F7CAC")
        self.hex_value.setReadOnly(True)
        self.rgb_value = QLineEdit("RGB(79, 124, 172)")
        self.rgb_value.setReadOnly(True)
        form = QFormLayout()
        form.addRow("HEX", self.hex_value)
        form.addRow("RGB", self.rgb_value)
        layout.addLayout(form)
        buttons = QHBoxLayout()
        choose = QPushButton("Choose color")
        choose.clicked.connect(self._choose_color)
        copy_hex = QPushButton("Copy HEX")
        copy_hex.clicked.connect(lambda: self._copy_value(self.hex_value.text()))
        copy_rgb = QPushButton("Copy RGB")
        copy_rgb.clicked.connect(lambda: self._copy_value(self.rgb_value.text()))
        buttons.addWidget(choose)
        buttons.addWidget(copy_hex)
        buttons.addWidget(copy_rgb)
        layout.addLayout(buttons)
        layout.addStretch()
        return page

    def _make_clipboard_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Recent text copied while DeskFlow is running."))
        self.clipboard_list = QListWidget()
        self.clipboard_list.itemDoubleClicked.connect(
            lambda item: QApplication.clipboard().setText(item.text())
        )
        layout.addWidget(self.clipboard_list)
        buttons = QHBoxLayout()
        copy = QPushButton("Copy selected")
        copy.clicked.connect(self._copy_selected_clipboard)
        clear = QPushButton("Clear history")
        clear.clicked.connect(self._clear_clipboard)
        buttons.addWidget(copy)
        buttons.addWidget(clear)
        buttons.addStretch()
        layout.addLayout(buttons)
        return page

    def _choose_folder(self) -> None:
        selected = QFileDialog.getExistingDirectory(self, "Choose a folder")
        if selected:
            self._folder = Path(selected)
            self.folder_label.setText(str(self._folder))
            self._preview_renames()

    def _preview_renames(self) -> None:
        if self._folder is None:
            QMessageBox.information(self, "Choose a folder", "Select a folder first.")
            return
        files = sorted(p.name for p in self._folder.iterdir() if p.is_file())
        start = self.number_start.value()
        self._rename_plan = plan_renames(
            files,
            find_text=self.find_input.text(),
            replace_text=self.replace_input.text(),
            prefix=self.prefix_input.text(),
            suffix=self.suffix_input.text(),
            number_start=start if start else None,
            number_width=self.number_width.value(),
        )
        self.rename_table.setRowCount(len(self._rename_plan))
        for row, (old, new) in enumerate(self._rename_plan):
            self.rename_table.setItem(row, 0, QTableWidgetItem(old))
            self.rename_table.setItem(row, 1, QTableWidgetItem(new))

    def _apply_renames(self) -> None:
        if self._folder is None or not self._rename_plan:
            QMessageBox.information(self, "Nothing to rename", "Preview a folder first.")
            return
        pairs = [(old, new) for old, new in self._rename_plan if old != new]
        if not pairs:
            QMessageBox.information(self, "No changes", "The preview contains no changes.")
            return
        destinations = [new.casefold() for _, new in pairs]
        if len(destinations) != len(set(destinations)):
            QMessageBox.warning(self, "Name conflict", "Two files would have the same name.")
            return
        source_names = {old.casefold() for old, _ in pairs}
        for _, new in pairs:
            target = self._folder / new
            if target.exists() and new.casefold() not in source_names:
                QMessageBox.warning(self, "Name conflict", f"'{new}' already exists.")
                return
        answer = QMessageBox.question(
            self,
            "Confirm rename",
            f"Rename {len(pairs)} file(s)? This changes filenames, not file contents.",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return

        completed: list[tuple[Path, Path]] = []
        try:
            # Move to temporary names first so swaps such as a.txt <-> b.txt are safe.
            staged: list[tuple[Path, Path, Path]] = []
            for index, (old, new) in enumerate(pairs):
                source = self._folder / old
                temporary = self._folder / f".deskflow-tmp-{index}-{source.name}"
                while temporary.exists():
                    temporary = temporary.with_name(temporary.name + "_")
                destination = self._folder / new
                source.rename(temporary)
                staged.append((temporary, destination, source))
            for temporary, destination, original in staged:
                temporary.rename(destination)
                completed.append((destination, original))
        except OSError as exc:
            for current, original in reversed(completed):
                if current.exists() and not original.exists():
                    current.rename(original)
            for temporary, _, original in staged if "staged" in locals() else []:
                if temporary.exists() and not original.exists():
                    temporary.rename(original)
            QMessageBox.critical(self, "Rename failed", str(exc))
            self._preview_renames()
            return

        QMessageBox.information(self, "Rename complete", f"Renamed {len(pairs)} file(s).")
        self._preview_renames()

    def _choose_color(self) -> None:
        color = QColorDialog.getColor(QColor(self.hex_value.text()), self, "Choose a color")
        if not color.isValid():
            return
        hex_value = color.name().upper()
        rgb_value = f"RGB({color.red()}, {color.green()}, {color.blue()})"
        self.hex_value.setText(hex_value)
        self.rgb_value.setText(rgb_value)
        self.color_swatch.setText(hex_value)
        self.color_swatch.setStyleSheet(f"background: {hex_value}; color: white;")

    @staticmethod
    def _copy_value(value: str) -> None:
        QApplication.clipboard().setText(value)

    def _poll_clipboard(self) -> None:
        value = QApplication.clipboard().text()
        if value and value != self._last_clipboard:
            self._last_clipboard = value
            self._clipboard.add(value)
            self.clipboard_list.clear()
            self.clipboard_list.addItems(self._clipboard.items())

    def _copy_selected_clipboard(self) -> None:
        item = self.clipboard_list.currentItem()
        if item:
            QApplication.clipboard().setText(item.text())

    def _clear_clipboard(self) -> None:
        self._clipboard.clear()
        self.clipboard_list.clear()
        self._last_clipboard = QApplication.clipboard().text()

    def _apply_style(self) -> None:
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #f5f7fa; color: #18212f; font-size: 10pt; }
            QLabel#title { font-size: 25pt; font-weight: 700; color: #17243a; }
            QLabel#section { font-size: 16pt; font-weight: 600; margin: 8px 0; }
            QLabel#muted { color: #6b7788; }
            QLabel#cardTitle { font-size: 12pt; font-weight: 600; }
            QWidget#card { background: white; border: 1px solid #e1e6ed; border-radius: 10px; }
            QTabWidget::pane { border: 1px solid #dce2ea; background: white; border-radius: 8px; }
            QTabBar::tab { padding: 10px 18px; color: #596579; }
            QTabBar::tab:selected { color: #2457a6; border-bottom: 2px solid #326bc5; }
            QLineEdit, QSpinBox, QTableWidget, QListWidget {
                background: white; border: 1px solid #d6dde7; border-radius: 5px; padding: 7px;
            }
            QPushButton { background: white; border: 1px solid #cbd4df; border-radius: 6px;
                          padding: 8px 14px; }
            QPushButton:hover { background: #edf2f8; }
            QPushButton#primary { background: #285eaa; color: white; border: 0; font-weight: 600; }
            QPushButton#primary:hover { background: #204e90; }
            QLabel#swatch { border-radius: 8px; font-size: 18pt; font-weight: 600; }
            QHeaderView::section { background: #edf1f6; padding: 7px; border: 0; }
        """)

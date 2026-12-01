"""Render streamed carriage returns and persist ordinary console lines."""
import codecs
from pathlib import Path

from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QPlainTextEdit


class ConsoleOutput:
    """Own one run's UTF-8 decoder and unfinished console line.

    CR updates replace the last block. Progress lines are rendered only;
    RunProgress owns their completed file record. Ordinary lines are appended.
    """

    def __init__(self, widget: QPlainTextEdit, path: Path | None):
        self.widget = widget
        self.path = path
        self.decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self.line = ""
        self.pending_cr = False
        self.progress = False

    def feed(self, data: bytes, *, final: bool = False) -> None:
        records = []
        for char in self.decoder.decode(data, final=final):
            if self.pending_cr:
                self.pending_cr = False
                if char != "\n":
                    self.line = ""
                    self.progress = True
            if char == "\r":
                self.pending_cr = True
            elif char == "\n":
                self._render(newline=True)
                if not self.progress:
                    records.append(self.line + "\n")
                self.line = ""
                self.progress = False
            else:
                self.line += char
        self._render(newline=False)
        if final and self.line and not self.progress:
            records.append(self.line)
            self.line = ""
        if records and self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as file:
                file.write("".join(records))

    def _render(self, *, newline: bool) -> None:
        bar = self.widget.verticalScrollBar()
        follow = bar.value() == bar.maximum()
        cursor = QTextCursor(self.widget.document())
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock,
                            QTextCursor.MoveMode.KeepAnchor)
        cursor.insertText(self.line)
        if newline:
            cursor.insertBlock()
        if follow:
            bar.setValue(bar.maximum())

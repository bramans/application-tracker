# src/app_tracker/presentation/views/documents_panel.py
"""Reusable panel to attach/open/delete documents for any application."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QComboBox, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt
from app_tracker.services.document_service import (
    DocumentService, DocumentServiceError
)


class DocumentsPanel(QWidget):
    def __init__(self, owner_type: str, owner_id: int, doc_types: list[str],
                 service: DocumentService | None = None):
        super().__init__()
        self.owner_type = owner_type
        self.owner_id = owner_id
        self.service = service or DocumentService()
        self._docs: list = []
        self._build_ui(doc_types)
        self.refresh()

    def _build_ui(self, doc_types: list[str]) -> None:
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Documents"))

        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)

        controls = QHBoxLayout()
        self.type_combo = QComboBox()
        self.type_combo.addItems(doc_types)
        self.add_btn = QPushButton("Attach File…")
        self.open_btn = QPushButton("Open")
        self.delete_btn = QPushButton("Delete")
        for w in (self.type_combo, self.add_btn, self.open_btn, self.delete_btn):
            controls.addWidget(w)
        layout.addLayout(controls)
        self.setLayout(layout)

        self.add_btn.clicked.connect(self._on_attach)
        self.open_btn.clicked.connect(self._on_open)
        self.delete_btn.clicked.connect(self._on_delete)
        self.list_widget.itemDoubleClicked.connect(self._on_open)

    def refresh(self) -> None:
        self._docs = self.service.list_for(self.owner_type, self.owner_id)
        self.list_widget.clear()
        for d in self._docs:
            name = d.file_path.split("_", 1)[-1]   # strip the uuid prefix for display
            item = QListWidgetItem(f"[{d.doc_type}] {name}")
            self.list_widget.addItem(item)

    def _selected(self):
        row = self.list_widget.currentRow()
        if row < 0 or row >= len(self._docs):
            return None
        return self._docs[row]

    def _on_attach(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Select a file", "",
            "Documents (*.pdf *.doc *.docx);;All files (*.*)")
        if not path:
            return
        try:
            self.service.attach(self.owner_type, self.owner_id,
                                self.type_combo.currentText(), path)
            self.refresh()
        except DocumentServiceError as e:
            QMessageBox.warning(self, "Attach failed", str(e))

    def _on_open(self) -> None:
        doc = self._selected()
        if not doc:
            QMessageBox.information(self, "Open", "Select a document first.")
            return
        try:
            self.service.open_document(doc)
        except DocumentServiceError as e:
            QMessageBox.warning(self, "Open failed", str(e))

    def _on_delete(self) -> None:
        doc = self._selected()
        if not doc:
            QMessageBox.information(self, "Delete", "Select a document first.")
            return
        if QMessageBox.question(self, "Confirm",
                                "Delete this document permanently?") == \
                QMessageBox.StandardButton.Yes:
            self.service.delete(doc)
            self.refresh()

# src/app_tracker/presentation/views/documents_dialog.py
"""A dialog that hosts the reusable DocumentsPanel for one application."""
from PyQt6.QtWidgets import QDialog, QVBoxLayout
from app_tracker.presentation.views.documents_panel import DocumentsPanel


class DocumentsDialog(QDialog):
    def __init__(self, parent, owner_type: str, owner_id: int,
                 doc_types: list[str]):
        super().__init__(parent)
        self.setWindowTitle("Manage Documents")
        self.resize(480, 400)
        layout = QVBoxLayout()
        layout.addWidget(DocumentsPanel(owner_type, owner_id, doc_types))
        self.setLayout(layout)

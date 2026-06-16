# src/app_tracker/presentation/views/master_list_view.py
"""Master's applications screen: search bar, table, add/edit/delete buttons."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QMessageBox, QHeaderView,
    QAbstractItemView
)
from PyQt6.QtCore import Qt
from app_tracker.presentation.viewmodels.master_viewmodel import MasterViewModel
from app_tracker.presentation.views.master_form_view import MasterFormDialog
from app_tracker.services.master_service import VALID_STATUSES


class MasterListView(QWidget):
    def __init__(self, viewmodel: MasterViewModel):
        super().__init__()
        self.vm = viewmodel
        self._rows: list = []          # keep entities behind the table rows
        self._build_ui()
        self._connect()
        self.vm.load()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()

        # --- Search bar ---
        search_row = QHBoxLayout()
        self.s_university = QLineEdit(); self.s_university.setPlaceholderText("University")
        self.s_faculty = QLineEdit();    self.s_faculty.setPlaceholderText("Faculty")
        self.s_master = QLineEdit();     self.s_master.setPlaceholderText("Master name")
        self.s_status = QComboBox();     self.s_status.addItem(""); self.s_status.addItems(VALID_STATUSES)
        self.search_btn = QPushButton("Search")
        self.clear_btn = QPushButton("Clear")
        for w in (self.s_university, self.s_faculty, self.s_master,
                  self.s_status, self.search_btn, self.clear_btn):
            search_row.addWidget(w)

        # --- Table ---
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Master", "University", "Faculty", "Type", "Status", "Deadline"])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers)

        # --- Action buttons ---
        actions = QHBoxLayout()
        self.add_btn = QPushButton("Add")
        self.edit_btn = QPushButton("Edit")
        self.docs_btn = QPushButton("Documents")
        actions.addWidget(self.docs_btn)
        self.export_btn = QPushButton("Export")
        actions.addWidget(self.export_btn)
        self.delete_btn = QPushButton("Delete")
        actions.addWidget(self.add_btn)
        actions.addWidget(self.edit_btn)
        actions.addWidget(self.delete_btn)
        actions.addStretch()

        self.status_label = QLabel("")

        layout.addWidget(QLabel("Master's Applications"))
        layout.addLayout(search_row)
        layout.addWidget(self.table)
        layout.addLayout(actions)
        layout.addWidget(self.status_label)
        self.setLayout(layout)

    def _connect(self) -> None:
        self.vm.data_changed.connect(self._render_table)
        self.vm.operation_failed.connect(
            lambda m: QMessageBox.warning(self, "Error", m))
        self.vm.operation_succeeded.connect(
            lambda m: self.status_label.setText(m))

        self.search_btn.clicked.connect(self._on_search)
        self.clear_btn.clicked.connect(self._on_clear)
        self.add_btn.clicked.connect(self._on_add)
        self.edit_btn.clicked.connect(self._on_edit)
        self.docs_btn.clicked.connect(self._on_documents)
        self.export_btn.clicked.connect(self._on_export)
        self.delete_btn.clicked.connect(self._on_delete)
        self.table.doubleClicked.connect(self._on_edit)

    def _render_table(self, apps: list) -> None:
        self._rows = apps
        self.table.setRowCount(len(apps))
        for r, app in enumerate(apps):
            values = [app.master_name, app.university_name, app.faculty_name,
                      app.application_type, app.status, app.deadline]
            for c, val in enumerate(values):
                self.table.setItem(r, c, QTableWidgetItem(val or ""))

    def _selected_app(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._rows):
            return None
        return self._rows[row]

    def _on_search(self) -> None:
        self.vm.search(
            university=self.s_university.text(),
            faculty=self.s_faculty.text(),
            master_name=self.s_master.text(),
            status=self.s_status.currentText(),
        )

    def _on_clear(self) -> None:
        self.s_university.clear(); self.s_faculty.clear()
        self.s_master.clear(); self.s_status.setCurrentIndex(0)
        self.vm.load()

    def _on_add(self) -> None:
        dlg = MasterFormDialog(self)
        if dlg.exec():
            app, pwd = dlg.get_data()
            self.vm.save(app, pwd, is_new=True)

    def _on_edit(self) -> None:
        app = self._selected_app()
        if not app:
            QMessageBox.information(self, "Edit", "Select a row first.")
            return
        dlg = MasterFormDialog(self, existing=app)
        if dlg.exec():
            updated, pwd = dlg.get_data()
            self.vm.save(updated, pwd, is_new=False)


    def _on_documents(self) -> None:
        app = self._selected_app()
        if not app:
            QMessageBox.information(self, "Documents", "Select a row first.")
            return
        from app_tracker.presentation.views.documents_dialog import DocumentsDialog
        dlg = DocumentsDialog(
            self, "master", app.id,
            ["application_pdf", "additional_document"])
        dlg.exec()

    def _on_export(self) -> None:
        from app_tracker.presentation.views.export_helper import export_with_dialog
        headers, rows = self.vm.export_rows()
        export_with_dialog(self, "Master Applications", headers, rows)


    def _on_delete(self) -> None:
        app = self._selected_app()
        if not app:
            QMessageBox.information(self, "Delete", "Select a row first.")
            return
        confirm = QMessageBox.question(
            self, "Confirm", f"Delete '{app.master_name}'?")
        if confirm == QMessageBox.StandardButton.Yes:
            self.vm.delete(app.id)

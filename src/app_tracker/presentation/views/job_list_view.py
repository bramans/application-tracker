# src/app_tracker/presentation/views/job_list_view.py
"""Jobs screen: search bar, table, add/edit/delete."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QLabel, QMessageBox, QHeaderView,
    QAbstractItemView
)
from app_tracker.presentation.viewmodels.job_viewmodel import JobViewModel
from app_tracker.presentation.views.job_form_view import JobFormDialog
from app_tracker.services.job_service import VALID_STATUSES


class JobListView(QWidget):
    def __init__(self, viewmodel: JobViewModel):
        super().__init__()
        self.vm = viewmodel
        self._rows: list = []
        self._build_ui()
        self._connect()
        self.vm.load()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()

        search_row = QHBoxLayout()
        self.s_company = QLineEdit(); self.s_company.setPlaceholderText("Company")
        self.s_title = QLineEdit();   self.s_title.setPlaceholderText("Job title")
        self.s_status = QComboBox();  self.s_status.addItem(""); self.s_status.addItems(VALID_STATUSES)
        self.search_btn = QPushButton("Search")
        self.clear_btn = QPushButton("Clear")
        for w in (self.s_company, self.s_title, self.s_status,
                  self.search_btn, self.clear_btn):
            search_row.addWidget(w)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Company", "Job Title", "Location", "Status",
             "Applied", "Follow-up"])
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers)

        actions = QHBoxLayout()
        self.add_btn = QPushButton("Add")
        self.edit_btn = QPushButton("Edit")
        self.docs_btn = QPushButton("Documents")
        actions.addWidget(self.docs_btn)
        self.export_btn = QPushButton("Export")
        actions.addWidget(self.export_btn)
        self.delete_btn = QPushButton("Delete")
        for b in (self.add_btn, self.edit_btn, self.delete_btn):
            actions.addWidget(b)
        actions.addStretch()

        self.status_label = QLabel("")

        layout.addWidget(QLabel("Job Applications"))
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

    def _render_table(self, jobs: list) -> None:
        self._rows = jobs
        self.table.setRowCount(len(jobs))
        for r, job in enumerate(jobs):
            values = [job.company_name, job.job_title, job.location,
                      job.status, job.application_date, job.follow_up_date]
            for c, val in enumerate(values):
                self.table.setItem(r, c, QTableWidgetItem(val or ""))

    def _selected(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._rows):
            return None
        return self._rows[row]

    def _on_search(self) -> None:
        self.vm.search(
            company=self.s_company.text(),
            job_title=self.s_title.text(),
            status=self.s_status.currentText(),
        )

    def _on_clear(self) -> None:
        self.s_company.clear(); self.s_title.clear()
        self.s_status.setCurrentIndex(0)
        self.vm.load()

    def _on_add(self) -> None:
        dlg = JobFormDialog(self)
        if dlg.exec():
            self.vm.save(dlg.get_data(), is_new=True)

    def _on_edit(self) -> None:
        job = self._selected()
        if not job:
            QMessageBox.information(self, "Edit", "Select a row first.")
            return
        dlg = JobFormDialog(self, existing=job)
        if dlg.exec():
            self.vm.save(dlg.get_data(), is_new=False)

    def _on_documents(self) -> None:
        job = self._selected()
        if not job:
            QMessageBox.information(self, "Documents", "Select a row first.")
            return
        from app_tracker.presentation.views.documents_dialog import DocumentsDialog
        dlg = DocumentsDialog(
            self, "job", job.id,
            ["cv", "cover_letter", "other"])
        dlg.exec()

    def _on_export(self) -> None:
        from app_tracker.presentation.views.export_helper import export_with_dialog
        headers, rows = self.vm.export_rows()
        export_with_dialog(self, "Job Applications", headers, rows)


    def _on_delete(self) -> None:
        job = self._selected()
        if not job:
            QMessageBox.information(self, "Delete", "Select a row first.")
            return
        if QMessageBox.question(self, "Confirm",
                                f"Delete '{job.company_name}'?") == \
                QMessageBox.StandardButton.Yes:
            self.vm.delete(job.id)

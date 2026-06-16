# src/app_tracker/presentation/views/export_helper.py
"""Shared helper: prompt for a file and export rows in the chosen format."""
from PyQt6.QtWidgets import QFileDialog, QMessageBox
from app_tracker.services.export_service import ExportService


def export_with_dialog(parent, title: str, headers: list[str],
                       rows: list[dict]) -> None:
    if not rows:
        QMessageBox.information(parent, "Export", "Nothing to export.")
        return

    path, selected_filter = QFileDialog.getSaveFileName(
        parent, "Export data", title.replace(" ", "_"),
        "CSV (*.csv);;Excel (*.xlsx);;PDF (*.pdf)")
    if not path:
        return

    service = ExportService()
    try:
        if path.endswith(".csv") or "CSV" in selected_filter:
            service.to_csv(path, headers, rows)
        elif path.endswith(".xlsx") or "Excel" in selected_filter:
            service.to_excel(path, headers, rows)
        elif path.endswith(".pdf") or "PDF" in selected_filter:
            service.to_pdf(path, title, headers, rows)
        else:
            service.to_csv(path, headers, rows)  # safe default
        QMessageBox.information(parent, "Export", f"Exported to:\n{path}")
    except Exception as e:
        QMessageBox.warning(parent, "Export failed", str(e))

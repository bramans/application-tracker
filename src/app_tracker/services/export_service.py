# src/app_tracker/services/export_service.py
"""
Exports application data to CSV, Excel, or PDF.
Each method takes a list of dict rows + headers, so it works for any module.
"""
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet


class ExportService:

    # ---------- CSV ----------
    def to_csv(self, path: str, headers: list[str], rows: list[dict]) -> None:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for row in rows:
                # keep only the columns in headers, in order
                writer.writerow({h: row.get(h, "") for h in headers})

    # ---------- Excel ----------
    def to_excel(self, path: str, headers: list[str], rows: list[dict],
                 sheet_title: str = "Applications") -> None:
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_title

        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill("solid", fgColor="2C3E50")

        ws.append(headers)
        for col, _ in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col)
            cell.font = header_font
            cell.fill = header_fill

        for row in rows:
            ws.append([str(row.get(h, "")) for h in headers])

        # Auto-size columns roughly by content length
        for col, header in enumerate(headers, start=1):
            max_len = max([len(header)] +
                          [len(str(r.get(header, ""))) for r in rows] + [10])
            ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = \
                min(max_len + 2, 40)

        wb.save(path)

    # ---------- PDF ----------
    def to_pdf(self, path: str, title: str, headers: list[str],
               rows: list[dict]) -> None:
        doc = SimpleDocTemplate(path, pagesize=landscape(A4),
                                leftMargin=cm, rightMargin=cm)
        styles = getSampleStyleSheet()
        elements = [Paragraph(title, styles["Title"])]

        data = [headers]
        for row in rows:
            data.append([str(row.get(h, "")) for h in headers])

        table = Table(data, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#ECF0F1")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        elements.append(table)
        doc.build(elements)

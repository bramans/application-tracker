# src/app_tracker/presentation/views/chart_canvas.py
"""A small reusable matplotlib canvas embedded as a Qt widget."""
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


class ChartCanvas(FigureCanvasQTAgg):
    def __init__(self, width=4, height=3):
        self.figure = Figure(figsize=(width, height))
        super().__init__(self.figure)

    def clear(self):
        self.figure.clear()

    def draw_pie(self, data: dict, title: str):
        """Pie chart from {label: value}, skipping zero values."""
        self.clear()
        ax = self.figure.add_subplot(111)
        labels = [k for k, v in data.items() if v > 0]
        values = [v for v in data.values() if v > 0]
        if values:
            ax.pie(values, labels=labels, autopct="%1.0f%%", startangle=90)
        else:
            ax.text(0.5, 0.5, "No data", ha="center", va="center")
        ax.set_title(title)
        self.figure.tight_layout()
        self.draw()

    def draw_bar(self, data: dict, title: str, color="#3498db"):
        """Bar chart from {label: value}."""
        self.clear()
        ax = self.figure.add_subplot(111)
        labels = list(data.keys())
        values = list(data.values())
        ax.bar(labels, values, color=color)
        ax.set_title(title)
        ax.tick_params(axis="x", rotation=45, labelsize=8)
        self.figure.tight_layout()
        self.draw()

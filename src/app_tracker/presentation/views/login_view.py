# src/app_tracker/presentation/views/login_view.py
"""Login screen. Pure UI: builds widgets, forwards events to the ViewModel."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal
from app_tracker.presentation.viewmodels.auth_viewmodel import AuthViewModel


class LoginView(QWidget):
    # View-level signals the parent window can listen to:
    show_register_requested = pyqtSignal()
    logged_in = pyqtSignal(object)   # carries the User on success

    def __init__(self, viewmodel: AuthViewModel):
        super().__init__()
        self.vm = viewmodel
        self._build_ui()
        self._connect_signals()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(12)

        title = QLabel("Application Tracker")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold;")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)  # hides text

        self.login_button = QPushButton("Login")
        self.register_link = QPushButton("No account? Register")
        self.register_link.setFlat(True)   # looks like a link, not a button

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: #c0392b;")  # red
        self.error_label.setWordWrap(True)

        for w in (title, self.username_input, self.password_input,
                  self.login_button, self.register_link, self.error_label):
            layout.addWidget(w)
        self.setLayout(layout)

    def _connect_signals(self) -> None:
        # View events -> call ViewModel
        self.login_button.clicked.connect(self._on_login_clicked)
        self.password_input.returnPressed.connect(self._on_login_clicked)  # Enter key
        self.register_link.clicked.connect(self.show_register_requested.emit)

        # ViewModel signals -> update the View
        self.vm.login_succeeded.connect(self._on_login_success)
        self.vm.login_failed.connect(self._on_login_failed)

    def reset(self) -> None:
        """Clear all fields and messages. Call every time we show this screen."""
        self.username_input.clear()
        self.password_input.clear()
        self.error_label.clear()
        self.error_label.setStyleSheet("color: #c0392b;")  # default red
        self.username_input.setFocus()

    def _on_login_clicked(self) -> None:
        self.error_label.setText("")
        self.vm.login(self.username_input.text(), self.password_input.text())

    def _on_login_success(self, user) -> None:
        self.logged_in.emit(user)

    def _on_login_failed(self, message: str) -> None:
        self.error_label.setStyleSheet("color: #c0392b;")  # ensure red
        self.error_label.setText(message)


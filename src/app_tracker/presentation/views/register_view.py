# src/app_tracker/presentation/views/register_view.py
"""Registration screen."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal
from app_tracker.presentation.viewmodels.auth_viewmodel import AuthViewModel


class RegisterView(QWidget):
    show_login_requested = pyqtSignal()
    registered = pyqtSignal(object)

    def __init__(self, viewmodel: AuthViewModel):
        super().__init__()
        self.vm = viewmodel
        self._build_ui()
        self._connect_signals()

    def _build_ui(self) -> None:
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(12)

        title = QLabel("Create Account")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold;")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username (min 3 characters)")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password (min 8 characters)")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText("Confirm password")
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.register_button = QPushButton("Register")
        self.login_link = QPushButton("Already have an account? Login")
        self.login_link.setFlat(True)

        self.message_label = QLabel("")
        self.message_label.setWordWrap(True)

        for w in (title, self.username_input, self.email_input,
                  self.password_input, self.confirm_input,
                  self.register_button, self.login_link, self.message_label):
            layout.addWidget(w)
        self.setLayout(layout)

    def _connect_signals(self) -> None:
        self.register_button.clicked.connect(self._on_register_clicked)
        self.login_link.clicked.connect(self.show_login_requested.emit)

        self.vm.register_succeeded.connect(self._on_success)
        self.vm.register_failed.connect(self._on_failed)

    def reset(self) -> None:
        """Clear all fields and messages."""
        self.username_input.clear()
        self.email_input.clear()
        self.password_input.clear()
        self.confirm_input.clear()
        self.message_label.clear()
        
        self.username_input.setFocus()


    def _on_register_clicked(self) -> None:
        self.message_label.setStyleSheet("color: #c0392b;")
        self.message_label.setText("")
        self.vm.register(
            self.username_input.text(),
            self.email_input.text(),
            self.password_input.text(),
            self.confirm_input.text(),
        )

    def _on_success(self, user) -> None:
        self.message_label.setStyleSheet("color: #27ae60;")  # green
        self.message_label.setText("Account created! You can now log in.")
        self.registered.emit(user)

    def _on_failed(self, message: str) -> None:
        self.message_label.setStyleSheet("color: #c0392b;")
        self.message_label.setText(message)

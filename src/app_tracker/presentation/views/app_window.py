# src/app_tracker/presentation/views/app_window.py
"""
Top-level window. Owns a stack of screens (login, register, main) and
switches between them based on signals from each view.
"""
from PyQt6.QtWidgets import QMainWindow, QStackedWidget
from app_tracker.services.session import Session
from app_tracker.presentation.viewmodels.auth_viewmodel import AuthViewModel
from app_tracker.presentation.views.login_view import LoginView
from app_tracker.presentation.views.register_view import RegisterView
from app_tracker.presentation.views.main_window_content import MainContent


class AppWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Application Tracker")
        self.resize(420, 480)

        self.session = Session()
        self.auth_vm = AuthViewModel(self.session)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Build auth screens
        self.login_view = LoginView(self.auth_vm)
        self.register_view = RegisterView(self.auth_vm)
        self.stack.addWidget(self.login_view)      # index 0
        self.stack.addWidget(self.register_view)   # index 1
        """"
        # Wire navigation between screens
        self.login_view.show_register_requested.connect(
            lambda: self.stack.setCurrentWidget(self.register_view))
        self.register_view.show_login_requested.connect(
            lambda: self.stack.setCurrentWidget(self.login_view))
        self.register_view.registered.connect(
            lambda _user: self.stack.setCurrentWidget(self.login_view))
        """

        # Wire navigation between screens (each handler resets the target screen)
        self.login_view.show_register_requested.connect(self._go_to_register)
        self.register_view.show_login_requested.connect(self._go_to_login)
        self.register_view.registered.connect(self._on_registered)

        # On successful login, build & show the main screen
        self.login_view.logged_in.connect(self._show_main)

        self.stack.setCurrentWidget(self.login_view)

    def _show_main(self, user) -> None:
        from app_tracker.presentation.views.main_shell import MainShell
        self.main_content = MainShell(self.session)
        self.main_content.logout_requested.connect(self._logout)
        self.stack.addWidget(self.main_content)
        self.stack.setCurrentWidget(self.main_content)
        self.resize(960, 620)
        self._show_reminders(user)        # <-- new

    def _show_reminders(self, user) -> None:
        from app_tracker.services.reminder_service import ReminderService
        from app_tracker.presentation.views.reminder_dialog import ReminderDialog
        reminders = ReminderService().upcoming(user.id, days_ahead=7)
        if reminders:                     # only pop up if there's something
            ReminderDialog(self, reminders).exec()


    def _logout(self) -> None:
        self.session.logout()
        self.stack.removeWidget(self.main_content)
        self.main_content.deleteLater()      # free the old shell
        self.login_view.reset()
        self.resize(420, 480)
        self.stack.setCurrentWidget(self.login_view)


    def _go_to_register(self) -> None:
        self.register_view.reset()
        self.stack.setCurrentWidget(self.register_view)

    def _go_to_login(self) -> None:
        self.login_view.reset()
        self.stack.setCurrentWidget(self.login_view)

    def _on_registered(self, _user) -> None:
        # After successful registration, return to a CLEAN login screen
        self.login_view.reset()
        self.login_view.error_label.setStyleSheet("color: #27ae60;")  # green
        self.login_view.error_label.setText("Account created! Please log in.")
        self.stack.setCurrentWidget(self.login_view)


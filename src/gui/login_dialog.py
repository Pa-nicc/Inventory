"""Login window."""
from PySide6.QtWidgets import (QDialog, QFormLayout, QLabel, QLineEdit,
                               QPushButton, QVBoxLayout, QHBoxLayout)

from src.service.auth_service import AuthService
from src.gui.user_dialog import ChangePasswordDialog

class LoginDialog(QDialog):
    def __init__(self, auth: AuthService) -> None:
        super().__init__()
        self.auth = auth
        self.user = None
        self.setWindowTitle("Engineering Inventory - Login")
        self.setMinimumWidth(340)

        self.username = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.error = QLabel("")
        self.error.setStyleSheet("color: #c0392b;")

        form = QFormLayout()
        form.addRow("Username / ID:", self.username)
        form.addRow("Password:", self.password)

        login = QPushButton("Log in")
        login.setDefault(True)
        login.clicked.connect(self.accept)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(cancel)
        buttons.addWidget(login)

        change = QPushButton("Change password")
        change.clicked.connect(self.on_change_password)
        buttons.insertWidget(0, change)       # puts it at the left of the button row

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.error)
        layout.addLayout(buttons)

    def accept(self) -> None:
        try:
            self.user = self.auth.login(self.username.text(), self.password.text())
        except ValueError as e:
            self.error.setText(str(e))
            self.password.clear()
            return
        super().accept()

    def on_change_password(self) -> None:
        dlg = ChangePasswordDialog(self.auth, self.username.text(), self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.password.clear()
            self.error.setText("Password changed. Please log in.")
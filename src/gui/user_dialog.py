"""Create-account dialog. Only the admin can open it."""
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout,
                               QLineEdit, QMessageBox, QVBoxLayout)

from src.service.auth_service import AuthService


class UserDialog(QDialog):
    def __init__(self, auth: AuthService, allow_admin: bool, parent=None) -> None:
        super().__init__(parent)
        self.auth = auth
        self.created_username = ""
        self.setWindowTitle("Create account")
        self.setMinimumWidth(360)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Student/faculty ID number, e.g. 2024-005")
        self.full_name = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm = QLineEdit()
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.role = QComboBox()
        self.role.addItems(["Student", "Faculty"] + (["Admin"] if allow_admin else []))

        form = QFormLayout()
        form.addRow("ID number (username) *", self.username)
        form.addRow("Full name *", self.full_name)
        form.addRow("Role *", self.role)
        form.addRow("Password * (min 6)", self.password)
        form.addRow("Confirm password *", self.confirm)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def accept(self) -> None:
        if self.password.text() != self.confirm.text():
            QMessageBox.warning(self, "Create account", "Passwords do not match.")
            return
        try:
            self.auth.register(self.username.text(), self.password.text(),
                               self.role.currentText(), self.full_name.text())
        except ValueError as e:
            QMessageBox.warning(self, "Create account", str(e))
            return
        self.created_username = self.username.text().strip()
        super().accept()
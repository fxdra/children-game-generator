from __future__ import annotations

from datetime import datetime
from html import escape
from turtle import left, right

from PySide6.QtCore import Qt, QMarginsF
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QHeaderView,
)

from app.repositories.packages_repository import PackagesRepository
from app.repositories.progress_repository import ProgressRepository


class CreatePackageDialog(QDialog):
    def __init__(self, activities: list[dict], parent=None):
        super().__init__(parent)
        self.setWindowTitle("Buat Paket Aktivitas")
        self.resize(760, 620)
        self.activities = activities
        self.selected_activities: list[dict] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        title = QLabel("Buat Paket Aktivitas")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Pilih tepat 8 aktivitas dari Library untuk dimasukkan ke satu paket.")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.package_name = QLineEdit()
        self.package_name.setPlaceholderText("Contoh: Petualangan Belajar Minggu 1")
        self.package_name.setObjectName("formInput")
        self.child_name = QLineEdit()
        self.child_name.setPlaceholderText("Nama anak")
        self.child_name.setObjectName("formInput")
        layout.addWidget(self.package_name)
        layout.addWidget(self.child_name)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Pilih", "Judul Aktivitas", "Kategori", "Jenis"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table, 1)

        self.selection_label = QLabel("0 / 8 aktivitas dipilih")
        self.selection_label.setObjectName("pageSubtitle")
        layout.addWidget(self.selection_label)

        buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        self.create_button = buttons.addButton("Buat Paket", QDialogButtonBox.AcceptRole)
        self.create_button.setObjectName("primaryButton")
        self.create_button.setEnabled(False)
        buttons.rejected.connect(self.reject)
        self.create_button.clicked.connect(self._accept_if_valid)
        layout.addWidget(buttons)

        self._populate_table()

    def _populate_table(self):
        self.table.setRowCount(len(self.activities))
        for row, activity in enumerate(self.activities):
            check_item = QTableWidgetItem()
            check_item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
            check_item.setCheckState(Qt.Unchecked)
            check_item.setData(Qt.UserRole, activity.get("id"))
            self.table.setItem(row, 0, check_item)
            self.table.setItem(row, 1, QTableWidgetItem(str(activity.get("title", ""))))
            self.table.setItem(row, 2, QTableWidgetItem(str(activity.get("category", ""))))
            self.table.setItem(row, 3, QTableWidgetItem(str(activity.get("activity_type", ""))))
        self.table.itemChanged.connect(self._update_selection)

    def _update_selection(self, _item=None):
        selected_rows = [
            row for row in range(self.table.rowCount())
            if self.table.item(row, 0).checkState() == Qt.Checked
        ]
        count = len(selected_rows)
        self.selection_label.setText(f"{count} / 8 aktivitas dipilih")
        self.create_button.setEnabled(count == 8)

    def _accept_if_valid(self):
        title = self.package_name.text().strip()
        child_name = self.child_name.text().strip()
        if not title or not child_name:
            QMessageBox.warning(self, "Data Belum Lengkap", "Nama paket dan nama anak wajib diisi.")
            return

        selected = []
        for row in range(self.table.rowCount()):
            check_item = self.table.item(row, 0)
            if check_item.checkState() == Qt.Checked:
                activity_id = check_item.data(Qt.UserRole)
                activity = next((item for item in self.activities if str(item.get("id")) == str(activity_id)), None)
                if activity:
                    selected.append(activity)
        if len(selected) != 8:
            return
        self.selected_activities = selected
        self.accept()


class CertificateManager(QWidget):
    def __init__(self, content_service, parent=None):
        super().__init__(parent)
        self.setObjectName("certificateManager")
        self.content_service = content_service
        self.packages_repository = PackagesRepository()
        self.progress_repository = ProgressRepository()
        self.current_package = None
        self._activity_checks: dict[str, QCheckBox] = {}
        self._setup_ui()
        self.refresh_packages()

    def _setup_ui(self):
        main = QVBoxLayout(self)
        main.setContentsMargins(28, 26, 28, 26)
        main.setSpacing(22)

        header = QHBoxLayout()
        heading = QVBoxLayout()
        title = QLabel("Certificate")
        title.setObjectName("pageTitle")
        subtitle = QLabel("Kelola sertifikat dan pantau penyelesaian aktivitas anak.")
        subtitle.setObjectName("pageSubtitle")
        heading.addWidget(title)
        heading.addWidget(subtitle)
        header.addLayout(heading)
        header.addStretch()
        self.create_package_button = QPushButton("+ Buat Paket")
        self.create_package_button.setObjectName("primaryButton")
        self.create_package_button.clicked.connect(self._create_package)
        header.addWidget(self.create_package_button)
        main.addLayout(header)

        body = QHBoxLayout()
        body.setSpacing(16)

        left = QFrame()
        left.setObjectName("certificatePanel")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(10)
        list_title = QLabel("Daftar Worksheet & Aktivitas")
        list_title.setObjectName("certificateSectionTitle")
        left_layout.addWidget(list_title)
        self.package_list = QListWidget()
        self.package_list.setObjectName("packageList")
        self.package_list.currentItemChanged.connect(self._select_package)
        left_layout.addWidget(self.package_list, 1)
        body.addWidget(left, 0)
        left.setMinimumWidth(260)
        left.setMaximumWidth(340)

        right = QFrame()
        right.setObjectName("certificatePanel")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(22, 20, 22, 20)
        right_layout.setSpacing(14)

        self.detail_title = QLabel("Pilih Paket Aktivitas")
        self.detail_title.setObjectName("certificateSectionTitle")
        self.detail_subtitle = QLabel("Pilih paket di sebelah kiri atau buat paket baru.")
        self.detail_subtitle.setObjectName("pageSubtitle")
        right_layout.addWidget(self.detail_title)
        right_layout.addWidget(self.detail_subtitle)

        self.progress_value = QLabel("0 / 8")
        self.progress_value.setObjectName("progressValue")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 8)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        right_layout.addWidget(self.progress_value)
        right_layout.addWidget(self.progress_bar)

        self.progress_hint = QLabel("Certificate terbuka setelah minimal 6 dari 8 aktivitas dikonfirmasi.")
        self.progress_hint.setObjectName("pageSubtitle")
        self.progress_hint.setWordWrap(True)
        right_layout.addWidget(self.progress_hint)

        self.activity_container = QWidget()
        self.activity_layout = QVBoxLayout(self.activity_container)
        self.activity_layout.setContentsMargins(0, 4, 0, 0)
        self.activity_layout.setSpacing(8)
        right_layout.addWidget(self.activity_container, 1)

        footer = QHBoxLayout()
        footer.addStretch()
        self.certificate_button = QPushButton("Buat Certificate PDF")
        self.certificate_button.setObjectName("primaryButton")
        self.certificate_button.setEnabled(False)
        self.certificate_button.clicked.connect(self._export_certificate)
        footer.addWidget(self.certificate_button)
        right_layout.addLayout(footer)
        right.setMinimumWidth(420)
        body.addWidget(right, 1)
        main.addLayout(body, 1)

        self._show_empty_detail()

        self.setStyleSheet("""
            QWidget#certificateManager {
                background-color: #F5F7FB;
                color: #1E293B;
                font-family: "Segoe UI";
            }

            QLabel#pageTitle {
                color: #172033;
                font-size: 25px;
                font-weight: 700;
                background: transparent;
            }

            QLabel#pageSubtitle {
                color: #64748B;
                font-size: 12px;
                background: transparent;
            }

            QFrame#certificatePanel {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }

            QLabel#certificateSectionTitle {
                color: #1E293B;
                font-size: 15px;
                font-weight: 700;
                background: transparent;
            }

            QLabel#progressValue {
                color: #2563EB;
                font-size: 22px;
                font-weight: 700;
                background: transparent;
            }

            QListWidget#packageList {
                background-color: #FFFFFF;
                border: none;
                outline: none;
                color: #334155;
                font-size: 12px;
            }

            QListWidget#packageList::item {
                padding: 13px 12px;
                margin: 3px 0;
                border-radius: 7px;
                border: 1px solid transparent;
            }

            QListWidget#packageList::item:hover {
                background-color: #F1F5F9;
            }

            QListWidget#packageList::item:selected {
                background-color: #EFF6FF;
                color: #1D4ED8;
                border: 1px solid #BFDBFE;
            }

            QFrame#activityProgressRow {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
            }

            QLabel#activityTitle {
                color: #1E293B;
                font-size: 12px;
                font-weight: 600;
                background: transparent;
            }

            QCheckBox {
                spacing: 8px;
                color: #334155;
            }

            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }

            QProgressBar {
                background-color: #E2E8F0;
                border: none;
                border-radius: 5px;
                height: 10px;
            }

            QProgressBar::chunk {
                background-color: #2563EB;
                border-radius: 5px;
            }

            QPushButton#primaryButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                padding: 11px 18px;
                font-size: 12px;
                font-weight: 600;
            }

            QPushButton#primaryButton:hover {
                background-color: #1D4ED8;
            }

            QPushButton#primaryButton:disabled {
                background-color: #CBD5E1;
                color: #64748B;
            }
        """)


    def refresh_packages(self):
        selected_id = self.current_package.get("package_id") if self.current_package else None
        self.package_list.blockSignals(True)
        self.package_list.clear()
        packages = self.packages_repository.list_packages()
        selected_item = None
        for package in packages:
            status = self.progress_repository.get_status(package["package_id"])
            label = f'{package["title"]}  ·  {status["confirmed_count"]}/8'
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, package["package_id"])
            self.package_list.addItem(item)
            if package["package_id"] == selected_id:
                selected_item = item
        self.package_list.blockSignals(False)
        if selected_item:
            self.package_list.setCurrentItem(selected_item)
        elif self.package_list.count():
            self.package_list.setCurrentRow(0)
        else:
            self.current_package = None
            self._show_empty_detail()

    def _show_empty_detail(self):
        self.detail_title.setText("Belum ada paket aktivitas")
        self.detail_subtitle.setText("Buat paket berisi 8 aktivitas dari Library untuk mulai mencatat progres.")
        self.progress_value.setText("0 / 8 aktivitas selesai")
        self.progress_bar.setValue(0)
        self.progress_hint.setText("Pilih 8 aktivitas yang sudah tersimpan di Library.")
        self.certificate_button.setEnabled(False)
        self._clear_activity_rows()

    def _clear_activity_rows(self):
        self._activity_checks.clear()
        while self.activity_layout.count():
            item = self.activity_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def _select_package(self, current, _previous=None):
        if current is None:
            self.current_package = None
            self._show_empty_detail()
            return
        package_id = current.data(Qt.UserRole)
        try:
            package = self.packages_repository.get(package_id)
            if not package:
                return
            self.current_package = package
            self._render_package()
        except Exception as error:
            QMessageBox.warning(self, "Paket Tidak Dapat Dibuka", str(error))

    def _render_package(self):
        self._clear_activity_rows()
        package = self.current_package
        status = self.progress_repository.get_status(package["package_id"])
        self.detail_title.setText(package["title"])
        self.detail_subtitle.setText(f'Nama anak: {package["child_name"]}  ·  8 aktivitas dalam paket')
        count = status["confirmed_count"]
        self.progress_value.setText(f"{count} / 8 aktivitas dikonfirmasi")
        self.progress_bar.setValue(count)
        if status["eligible"]:
            self.progress_hint.setText("Syarat terpenuhi. Certificate sudah dapat dibuat.")
        else:
            self.progress_hint.setText(f'Masih membutuhkan {status["remaining_count"]} konfirmasi untuk membuka Certificate.')
        self.certificate_button.setEnabled(status["eligible"])

        confirmed = set(self.progress_repository.load(package["package_id"])["confirmed_activities"])
        for index, activity in enumerate(package["activities"], start=1):
            row = QFrame()
            row.setObjectName("activityProgressRow")
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(12, 9, 12, 9)
            row_layout.setSpacing(12)
            check = QCheckBox()
            check.setChecked(activity["id"] in confirmed)
            check.setCursor(Qt.PointingHandCursor)
            check.stateChanged.connect(
                lambda state, activity_id=activity["id"]: self._toggle_confirmation(activity_id, state == Qt.Checked)
            )
            info = QVBoxLayout()
            name = QLabel(f'{index}. {activity["title"]}')
            name.setObjectName("activityTitle")
            meta = QLabel(f'{activity["category"]}  ·  {activity["activity_type"]}')
            meta.setObjectName("pageSubtitle")
            info.addWidget(name)
            info.addWidget(meta)
            row_layout.addWidget(check)
            row_layout.addLayout(info, 1)
            self.activity_layout.addWidget(row)
            self._activity_checks[activity["id"]] = check
        self.activity_layout.addStretch()

    def _toggle_confirmation(self, activity_id: str, confirmed: bool):
        if not self.current_package:
            return
        package_id = self.current_package["package_id"]
        try:
            if confirmed:
                self.progress_repository.confirm_activity(package_id, activity_id)
            else:
                self.progress_repository.unconfirm_activity(package_id, activity_id)
            self._refresh_current_status()
        except Exception as error:
            QMessageBox.warning(self, "Progres Tidak Tersimpan", str(error))
            self._render_package()

    def _refresh_current_status(self):
        package_id = self.current_package["package_id"]
        status = self.progress_repository.get_status(package_id)
        count = status["confirmed_count"]
        self.progress_value.setText(f"{count} / 8 aktivitas dikonfirmasi")
        self.progress_bar.setValue(count)
        if status["eligible"]:
            self.progress_hint.setText("Syarat terpenuhi. Certificate sudah dapat dibuat.")
        else:
            self.progress_hint.setText(f'Masih membutuhkan {status["remaining_count"]} konfirmasi untuk membuka Certificate.')
        self.certificate_button.setEnabled(status["eligible"])
        current = self.package_list.currentItem()
        if current:
            current.setText(f'{self.current_package["title"]}  ·  {count}/8')

    def _create_package(self):
        try:
            activities = self.content_service.list_content()
        except Exception as error:
            QMessageBox.warning(self, "Library Tidak Dapat Dibaca", str(error))
            return
        if len(activities) < 8:
            QMessageBox.information(
                self,
                "Aktivitas Belum Cukup",
                f"Library baru memiliki {len(activities)} aktivitas aktif. Paket membutuhkan minimal 8 aktivitas tersimpan.",
            )
            return
        dialog = CreatePackageDialog(activities, self)
        if dialog.exec() != QDialog.Accepted:
            return
        try:
            package = self.packages_repository.create(
                dialog.package_name.text(),
                dialog.child_name.text(),
                dialog.selected_activities,
            )
            self.current_package = package
            self.refresh_packages()
            for row in range(self.package_list.count()):
                item = self.package_list.item(row)
                if item.data(Qt.UserRole) == package["package_id"]:
                    self.package_list.setCurrentItem(item)
                    break
        except Exception as error:
            QMessageBox.warning(self, "Paket Gagal Dibuat", str(error))

    def _export_certificate(self):
        if not self.current_package:
            return
        status = self.progress_repository.get_status(self.current_package["package_id"])
        if not status["eligible"]:
            QMessageBox.information(self, "Certificate Terkunci", "Minimal 6 dari 8 aktivitas harus dikonfirmasi.")
            return
        suggested = f'Certificate_{self.current_package["child_name"].replace(" ", "_")}.pdf'
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Simpan Certificate", suggested, "PDF (*.pdf)"
        )
        if not file_path:
            return
        if not file_path.lower().endswith(".pdf"):
            file_path += ".pdf"

        package = self.current_package
        completed_date = datetime.now().strftime("%d %B %Y")
        html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
            body {{ font-family: "Arial"; color: #172033; }}
            .certificate {{ border: 8px double #D5A642; padding: 42px 34px; text-align: center; }}
            .eyebrow {{ color: #9A762A; font-size: 15pt; letter-spacing: 3px; }}
            h1 {{ font-size: 34pt; color: #172033; margin: 22px 0 8px; }}
            .child {{ font-size: 27pt; color: #2F6FED; font-weight: bold; margin: 26px 0; }}
            .body {{ font-size: 15pt; line-height: 1.6; }}
            .package {{ font-weight: bold; }}
            .footer {{ margin-top: 46px; color: #6B7688; font-size: 11pt; }}
            .seal {{ margin: 28px auto 0; border: 2px solid #D5A642; border-radius: 50%; width: 110px; height: 70px; padding-top: 38px; color: #9A762A; font-weight: bold; }}
        </style></head><body><div class="certificate">
            <div class="eyebrow">GAMEANAK • APRESIASI BELAJAR</div>
            <h1>SERTIFIKAT PENCAPAIAN</h1>
            <p class="body">Diberikan kepada</p>
            <div class="child">{escape(package['child_name'])}</div>
            <p class="body">Atas semangat dan usaha dalam menyelesaikan rangkaian aktivitas<br>
            <span class="package">{escape(package['title'])}</span><br>
            dengan menyelesaikan dan mendapatkan konfirmasi orang tua pada<br>
            <b>{status['confirmed_count']} dari 8 aktivitas</b>.</p>
            <div class="seal">HEBAT!</div>
            <div class="footer">Diterbitkan pada {completed_date}<br>GameAnak • Belajar, Bermain, Bertumbuh</div>
        </div></body></html>"""
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(file_path)
        printer.setPageSize(QPrinter.A4)
        printer.setPageMargins(QMarginsF(14, 14, 14, 14))
        document = QTextDocument()
        document.setHtml(html)
        document.print_(printer)
        QMessageBox.information(self, "Certificate Berhasil Dibuat", f"Certificate tersimpan di:\n{file_path}")

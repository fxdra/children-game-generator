from pathlib import Path

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import (
    QColor,
    QFont,
    QPainter,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.services.numerasi_quest_pdf import NumerasiQuestPDFService


class NumerasiQuestCanvas(QWidget):
    """Canvas preview halaman A4 Numerasi Quest."""

    NAVY = QColor("#172033")
    BLUE = QColor("#2F6FED")
    TEXT = QColor("#344054")
    MUTED = QColor("#667085")
    BORDER = QColor("#DCE1E8")
    LIGHT_BG = QColor("#F8F9FB")
    LIGHT_BLUE = QColor("#EEF3FF")

    def __init__(self, quest_data: dict):
        super().__init__()

        self.quest_data = quest_data
        self.page_index = 0

        project_root = Path(__file__).resolve().parents[2]

        template_path = project_root / "templates" / "quest" /"numerasi_quest_template.png"
        self.template_image = QPixmap(str(template_path))
        print("PROJECT ROOT :", project_root)
        print("TEMPLATE PATH:", template_path)
        print("FILE EXISTS  :", template_path.exists())
        print("IMAGE LOADED :", not self.template_image.isNull())

        self.setMinimumSize(500, 707)
        self.setAttribute(Qt.WA_StyledBackground, True)

    @staticmethod
    def _unique_objects(missions):
        result = []
        seen = set()

        for mission in missions:
            for item in mission.get("objects", []):
                item = str(item).strip()

                if not item:
                    continue

                key = item.casefold()

                if key not in seen:
                    seen.add(key)
                    result.append(item)

        return result

    def set_page(self, page_index: int):
        self.page_index = page_index
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.fillRect(self.rect(), QColor("#DCE1E8"))

        width = self.width()
        height = self.height()

        page_width = min(width - 16, (height - 16) * 210 / 297)
        page_height = page_width * 297 / 210

        page_x = (width - page_width) / 2
        page_y = (height - page_height) / 2

        page_rect = QRectF(
            page_x,
            page_y,
            page_width,
            page_height,
        )

        painter.fillRect(page_rect, Qt.white)

        painter.save()
        painter.translate(page_x, page_y)
        painter.scale(page_width / 595, page_height / 842)

        if self.page_index == 0:
            self._draw_child_page(painter)
        else:
            self._draw_parent_page(painter)

        painter.restore()
        painter.end()

    def _draw_header(self, painter, title, subtitle):
        painter.setPen(Qt.NoPen)
        painter.setBrush(self.BLUE)
        painter.drawRoundedRect(
            QRectF(42, 35, 511, 88),
            10,
            10,
        )

        painter.setPen(Qt.white)

        title_font = QFont("Arial", 19)
        title_font.setBold(True)
        painter.setFont(title_font)

        painter.drawText(
            QRectF(55, 48, 485, 38),
            Qt.AlignCenter,
            title,
        )

        subtitle_font = QFont("Arial", 9)
        painter.setFont(subtitle_font)

        painter.drawText(
            QRectF(55, 86, 485, 20),
            Qt.AlignCenter,
            subtitle,
        )
   
    def _draw_child_page(self, painter):
        data = self.quest_data

        # Gambar template sebagai background halaman A4.
        if self.template_image.isNull():
            painter.setPen(self.TEXT)
            painter.drawText(
                QRectF(42, 100, 511, 40),
                Qt.AlignCenter,
                "Template Numerasi Quest tidak ditemukan.",
            )
            return

        painter.drawPixmap(
            QRectF(0, 0, 595, 842),
            self.template_image,
            QRectF(self.template_image.rect()),
        )

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#FFF0B8"))
        painter.drawRoundedRect(
            QRectF(180, 116, 235, 37),
            8,
            8,
        )

        title = str(
            data.get("activity_title", "NUMERASI QUEST")
        ).upper()

        painter.setPen(QColor("#172F5C"))

        title_font = QFont("Arial", 19)
        title_font.setBold(True)
        painter.setFont(title_font)

        painter.drawText(
            QRectF(180, 116, 235, 37),
            Qt.AlignCenter,
            title,
        )

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#D9F0FF"))
        painter.drawRoundedRect(
            QRectF(123, 160, 349, 29),
            14,
            14,
        )

        banner_text = (
            "Selesaikan setiap misi untuk menuntaskan petualangan!"
        )

        painter.setPen(QColor("#172F5C"))

        banner_font = QFont("Arial", 9)
        banner_font.setBold(True)
        painter.setFont(banner_font)

        painter.drawText(
            QRectF(130, 160, 335, 29),
            Qt.AlignCenter,
            banner_text,
        )

        objects = self._unique_objects(
            data.get("missions", [])
        )

        # Area checklist: 4 kolom x maksimal 10 baris.
        columns = 4
        rows_per_column = 10

        top_y = 222
        bottom_y = 735

        total_width = 500
        column_gap = 7
        column_width = (
            total_width - (columns - 1) * column_gap
        ) / columns

        row_height = (
            bottom_y - top_y
        ) / rows_per_column

        for index, item in enumerate(objects):
            column = index // rows_per_column
            row = index % rows_per_column

            if column >= columns:
                break

            x = (
                43
                + column * (column_width + column_gap)
            )

            y = top_y + row * row_height

            # Checkbox
            painter.setPen(QPen(QColor("#2F6FED"), 1.5))
            painter.setBrush(Qt.NoBrush)

            painter.drawRoundedRect(
                QRectF(x, y + 5, 11, 11),
                2,
                2,
            )

            # Nama objek
            painter.setPen(QColor("#344054"))

            font_size = 8 if len(item) <= 17 else 7
            painter.setFont(QFont("Arial", font_size))

            painter.drawText(
                QRectF(
                    x + 16,
                    y,
                    column_width - 19,
                    34,
                ),
                Qt.AlignLeft | Qt.AlignVCenter | Qt.TextWordWrap,
                item,
            )

    def _draw_parent_page(self, painter):
        data = self.quest_data

        self._draw_header(
            painter,
            "PANDUAN ORANG TUA",
            "Petunjuk mendampingi aktivitas Numerasi Quest",
        )

        painter.setPen(self.TEXT)
        painter.setFont(QFont("Arial", 8))

        painter.drawText(
            QRectF(42, 137, 300, 20),
            Qt.AlignLeft | Qt.AlignVCenter,
            f"Jenis Quest: {data.get('quest_type', '-')}",
        )

        painter.drawText(
            QRectF(300, 137, 253, 20),
            Qt.AlignRight | Qt.AlignVCenter,
            f"Usia: {data.get('age', '-')} | "
            f"Kesulitan: {data.get('difficulty', '-')}",
        )

        sections = [
            (
                "Tujuan Pembelajaran",
                "- Mengenali angka dan memahami jumlah benda.\n"
                "- Melatih observasi dan klasifikasi objek.\n"
                "- Melatih kemampuan mengikuti instruksi sederhana.",
            ),
            (
                "Persiapan",
                "Pastikan objek pencarian tersedia dan aman dijangkau "
                "anak. Pilih area yang nyaman, tidak terlalu ramai, "
                "dan bebas dari benda berbahaya.",
            ),
            (
                "Cara Mendampingi",
                "Bacakan satu instruksi dalam satu waktu. Berikan "
                "contoh jika diperlukan, dampingi anak mencari objek, "
                "dan beri waktu istirahat apabila anak mulai lelah. "
                "Tidak perlu membandingkan kecepatan anak.",
            ),
        ]

        y = 172

        for title, content in sections:
            title_font = QFont("Arial", 10)
            title_font.setBold(True)
            painter.setFont(title_font)
            painter.setPen(self.NAVY)

            painter.drawText(
                QRectF(42, y, 511, 20),
                Qt.AlignLeft | Qt.AlignVCenter,
                title,
            )

            y += 22

            painter.setFont(QFont("Arial", 8))
            painter.setPen(self.TEXT)

            painter.drawText(
                QRectF(45, y, 505, 48),
                Qt.AlignLeft | Qt.TextWordWrap,
                content,
            )

            y += 52

        title_font = QFont("Arial", 10)
        title_font.setBold(True)
        painter.setFont(title_font)
        painter.setPen(self.NAVY)

        painter.drawText(
            QRectF(42, y, 511, 22),
            Qt.AlignLeft | Qt.AlignVCenter,
            "Panduan Setiap Misi",
        )

        y += 27

        missions = data.get("missions", [])
        column_width = 249
        column_gap = 13
        column_y = [y, y]

        for index, mission in enumerate(missions):
            column = index % 2
            x = 42 + column * (column_width + column_gap)

            title = mission.get(
                "title", f"Misi {index + 1}"
            )
            instruction = mission.get("instruction", "")
            guide = mission.get("parent_guide", "")

            content = (
                f"{title}\n"
                f"Instruksi: {instruction}\n"
                f"Pendampingan: {guide}"
            )

            font_size = 7
            card_height = min(
                115,
                max(75, 48 + len(content) * 0.28),
            )

            card_y = column_y[column]

            painter.setPen(QPen(self.BORDER, 1))
            painter.setBrush(self.LIGHT_BG)

            painter.drawRoundedRect(
                QRectF(x, card_y, column_width, card_height),
                5,
                5,
            )

            painter.setPen(self.TEXT)
            painter.setFont(QFont("Arial", font_size))

            painter.drawText(
                QRectF(
                    x + 8,
                    card_y + 7,
                    column_width - 16,
                    card_height - 14,
                ),
                Qt.AlignLeft | Qt.TextWordWrap,
                content,
            )

            column_y[column] += card_height + 7

        painter.setPen(Qt.NoPen)
        painter.setBrush(self.LIGHT_BLUE)

        painter.drawRoundedRect(
            QRectF(42, 790, 511, 25),
            5,
            5,
        )

        painter.setPen(self.NAVY)
        painter.setFont(QFont("Arial", 7))
        painter.drawText(
            QRectF(48, 790, 499, 25),
            Qt.AlignCenter,
            "Berikan apresiasi atas usaha anak, bukan hanya hasil akhirnya.",
        )


class NumerasiQuestPreviewDialog(QDialog):
    def __init__(
        self,
        quest_data: dict,
        parent=None,
        cleanup_callback=None,
    ):
        super().__init__(parent)

        self.quest_data = quest_data
        self.cleanup_callback = cleanup_callback

        self.current_page = 0

        self.setWindowTitle("Preview Numerasi Quest")
        self.resize(900, 850)
        self.setMinimumSize(700, 700)

        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)

        title = QLabel("Preview Numerasi Quest")
        title.setObjectName("pageTitle")
        main_layout.addWidget(title)

        subtitle = QLabel(
            "Periksa lembar aktivitas anak dan panduan orang tua."
        )
        subtitle.setObjectName("pageSubtitle")
        main_layout.addWidget(subtitle)

        navigation_layout = QHBoxLayout()
        navigation_layout.setSpacing(8)

        self.child_page_button = QPushButton("Lembar Misi Anak")
        self.child_page_button.setObjectName("primaryButton")
        self.child_page_button.clicked.connect(
            lambda: self._set_page(0)
        )

        self.parent_page_button = QPushButton("Panduan Orang Tua")
        self.parent_page_button.setObjectName("secondaryButton")
        self.parent_page_button.clicked.connect(
            lambda: self._set_page(1)
        )

        navigation_layout.addWidget(self.child_page_button)
        navigation_layout.addWidget(self.parent_page_button)
        navigation_layout.addStretch()

        main_layout.addLayout(navigation_layout)

        self.page_label = QLabel("Halaman 1 dari 2")
        self.page_label.setObjectName("pageSubtitle")
        main_layout.addWidget(self.page_label)

        self.canvas = NumerasiQuestCanvas(self.quest_data)
        main_layout.addWidget(self.canvas, 1, Qt.AlignCenter)

        footer_layout = QHBoxLayout()
        footer_layout.addStretch()

        export_button = QPushButton("Export PDF")
        export_button.setObjectName("primaryButton")
        export_button.clicked.connect(self._export_pdf)

        close_button = QPushButton("Tutup")
        close_button.setObjectName("secondaryButton")
        close_button.clicked.connect(self.close)

        footer_layout.addWidget(export_button)
        footer_layout.addWidget(close_button)

        main_layout.addLayout(footer_layout)

        self._set_page(0)

    def _set_page(self, page_index: int):
        self.current_page = page_index
        self.canvas.set_page(page_index)

        self.page_label.setText(
            f"Halaman {page_index + 1} dari 2"
        )

        self.child_page_button.setObjectName(
            "primaryButton" if page_index == 0
            else "secondaryButton"
        )

        self.parent_page_button.setObjectName(
            "primaryButton" if page_index == 1
            else "secondaryButton"
        )

        # Refresh stylesheet setelah objectName berubah.
        for button in (
            self.child_page_button,
            self.parent_page_button,
        ):
            button.style().unpolish(button)
            button.style().polish(button)
            button.update()

    def _export_pdf(self):
        title = str(
            self.quest_data.get(
                "activity_title", "numerasi_quest"
            )
        )

        safe_title = "".join(
            char
            for char in title
            if char.isalnum() or char in (" ", "-", "_")
        ).strip() or "numerasi_quest"

        default_path = str(
            Path("output") / "pdf" / f"{safe_title}.pdf"
        )

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Simpan Numerasi Quest PDF",
            default_path,
            "PDF Files (*.pdf)",
        )

        if not file_path:
            return

        if not file_path.lower().endswith(".pdf"):
            file_path += ".pdf"

        try:
            NumerasiQuestPDFService.generate(
                self.quest_data,
                file_path,
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Gagal Export PDF",
                f"Terjadi kesalahan saat membuat PDF:\n{error}",
            )
            return

        cleanup_error = None

        if self.cleanup_callback:
            try:
                self.cleanup_callback()
            except Exception as error:
                cleanup_error = error

        if cleanup_error:
            QMessageBox.warning(
                self,
                "PDF Berhasil, Cleanup Gagal",
                (
                    f"PDF berhasil disimpan:\n{file_path}\n\n"
                    "Namun data Content Library belum berhasil "
                    f"dibersihkan:\n{cleanup_error}"
                ),
            )
            return

        QMessageBox.information(
            self,
            "Berhasil",
            f"Numerasi Quest berhasil disimpan:\n{file_path}",
        )

import uuid

from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QWidget,
)
from numpy import record

from app.core.activity_router import ActivityRouter
from app.ui.dashboard import Dashboard
from app.ui.material_editor import MaterialEditor
from app.ui.bahasa_matching_card_editor import BahasaMatchingCardEditor
from app.ui.numerasi_matching_card_editor import NumerasiMatchingCardEditor
from app.ui.materials import Materials
from app.ui.sidebar import Sidebar
from app.ui.certificate_manager import CertificateManager
from app.ui.worksheet_editor import WorksheetEditor
from app.ui.worksheet_preview import WorksheetPreviewDialog
from app.ui.numerasi_matching_card_preview import NumerasiMatchingCardPreviewDialog
from app.ui.numerasi_maze_preview import NumerasiMazePreviewDialog
from app.ui.numerasi_quest import NumerasiQuestEditor
from app.ui.numerasi_quest_preview import NumerasiQuestPreviewDialog
from app.ui.bahasa_matching_card_preview import MatchingCardPreviewDialog
from app.ui.coloring_editor import ColoringEditor
from app.ui.coloring_preview import ColoringPreviewDialog
from app.ui.maze_activity_editor import MazeActivityEditor
from app.ui.puzzle_maze_preview import PuzzleMazePreviewDialog
from app.ui.tracing_preview import TracingPreviewDialog
from app.ui.flashcard_preview import FlashcardPreviewDialog
from app.services.content_service import ContentService

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Game Edukasi Anak")
        self.resize(1200, 760)
        self.setMinimumSize(1000, 650)
        self.content_service = ContentService()
        self.current_generation_group_id = None
        self.activity_router = ActivityRouter()

        self._setup_ui()
        self._setup_style()
    
    def _setup_ui(self):
        # CENTRAL WIDGET
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        # SIDEBAR
        self.sidebar = Sidebar()
        # PAGE CONTAINER
        self.pages = QStackedWidget()
        # PAGES
        self.dashboard = Dashboard()
        self.materials = Materials()
        self.certificate_manager = CertificateManager(self.content_service)
        self.material_editor = MaterialEditor()
        self.bahasa_matching_card_editor = BahasaMatchingCardEditor()
        self.numerasi_matching_card_editor = NumerasiMatchingCardEditor()
        self.worksheet_editor = WorksheetEditor()
        self.numerasi_quest_editor = NumerasiQuestEditor()
        self.coloring_editor = ColoringEditor()
        self.maze_activity_editor = MazeActivityEditor()
        self.pages.addWidget(self.dashboard)
        self.pages.addWidget(self.materials)
        self.pages.addWidget(self.certificate_manager)
        self.pages.addWidget(self.material_editor)
        self.pages.addWidget(self.worksheet_editor)
        self.pages.addWidget(self.bahasa_matching_card_editor)
        self.pages.addWidget(self.numerasi_matching_card_editor)
        self.pages.addWidget(self.numerasi_quest_editor)
        self.pages.addWidget(self.coloring_editor)
        self.pages.addWidget(self.maze_activity_editor)
        
        # MAIN LAYOUT
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.pages, 1)
        self.setCentralWidget(central_widget)
        
        # SIGNALS
        self.sidebar.navigation_changed.connect(
            self._change_page
        )
        self.materials.create_requested.connect(
            self._open_material_editor
        )
        self.material_editor.back_requested.connect(
            self._back_to_materials
        )
        self.material_editor.setup_completed.connect(
            self._material_setup_completed
        )
        self.bahasa_matching_card_editor.back_requested.connect(
            self._back_to_material_editor
        )
        self.numerasi_matching_card_editor.back_requested.connect(
            self._back_to_material_editor
        )
        self.numerasi_matching_card_editor.preview_requested.connect(
            self._numerasi_matching_card_preview
        )
        self.numerasi_quest_editor.back_requested.connect(
            self._back_to_material_editor
        )
        self.numerasi_quest_editor.preview_requested.connect(
            self._numerasi_quest_preview
        )
        self.coloring_editor.back_requested.connect(
            self._back_to_material_editor
        )
        self.coloring_editor.preview_requested.connect(
            self._coloring_preview
        )
        self.bahasa_matching_card_editor.preview_requested.connect(
            self._matching_card_preview
        )
        self.worksheet_editor.back_requested.connect(
            self._back_to_material_editor
        )
        self.worksheet_editor.preview_requested.connect(
            self._worksheet_preview
        )
        self.maze_activity_editor.back_requested.connect(
            self._back_to_material_editor
        )
        self.maze_activity_editor.preview_requested.connect(
            self._maze_preview
        )
    
    # PAGE NAVIGATION
    def _change_page(self, page_name: str):
        if page_name == "dashboard":
            self.pages.setCurrentWidget(self.dashboard)
        elif page_name == "materials":
            self.pages.setCurrentWidget(self.materials)
        elif page_name == "certificates":
            self.certificate_manager.refresh_packages()
            self.pages.setCurrentWidget(self.certificate_manager)
    
    def _open_material_editor(self):
        self.material_editor.reset_form()
        self.pages.setCurrentWidget(self.material_editor)
    
    def _back_to_materials(self):
        self.pages.setCurrentWidget(self.materials)
    
    def _back_to_material_editor(self):
        self.pages.setCurrentWidget(self.material_editor)
    
    # MATERIAL SETUP
    def _material_setup_completed(self, material_data: dict):
        category = material_data.get("category")
        activity_type = material_data.get("activity_type")

        # Validasi kategori dan aktivitas melalui ActivityRouter
        route = self.activity_router.resolve(
            category,
            activity_type,
        )

        if not route["valid"]:
            QMessageBox.information(
                self,
                "Aktivitas Tidak Dikenali",
                (
                    f"Kategori: '{category}'\n"
                    f"Aktivitas: '{activity_type}'\n\n"
                    "Aktivitas tersebut belum terdaftar "
                    "di Activity Router."
                ),
            )
            return

        route_key = route["route"]

        # ROUTING EDITOR
        if route_key.endswith(":Worksheet"):
            self.worksheet_editor.reset_form()
            self.worksheet_editor.set_material_data(material_data)
            self.pages.setCurrentWidget(self.worksheet_editor)

        elif route_key == "Numerasi:Matching Card":
            self.numerasi_matching_card_editor.reset_form()
            self.numerasi_matching_card_editor.set_material_data(material_data)
            self.pages.setCurrentWidget(self.numerasi_matching_card_editor)

        elif route_key == "Numerasi:Quest":
            self.numerasi_quest_editor.reset_form()
            self.numerasi_quest_editor.set_material_data(material_data)
            self.pages.setCurrentWidget(self.numerasi_quest_editor)

        elif route_key == "Bahasa:Matching Card":
            self.bahasa_matching_card_editor.reset_form()
            self.bahasa_matching_card_editor.set_material_data(
                material_data
            )
            self.pages.setCurrentWidget(
                self.bahasa_matching_card_editor
            )

        elif route_key.endswith(":Coloring"):
            self.coloring_editor.reset_form()
            self.coloring_editor.set_material_data(material_data)
            self.pages.setCurrentWidget(self.coloring_editor)

        elif (
            route_key.endswith(":Maze / Tracing")
            or route_key.endswith(":Maze")
        ):
            self.maze_activity_editor.reset_form()
            self.maze_activity_editor.set_material_data(material_data)
            self.pages.setCurrentWidget(self.maze_activity_editor)

        elif route_key == "Numerasi:Flashcard":
            self._number_card_preview()

        else:
            QMessageBox.information(
                self,
                "Editor Belum Tersedia",
                (
                    f"Kategori: '{category}'\n"
                    f"Aktivitas: '{activity_type}'\n\n"
                    "Routing sudah dikenali, tetapi editor "
                    "untuk aktivitas ini belum tersedia."
                ),
            )
        self.current_generation_group_id = str(uuid.uuid4())

    def _save_to_content_library(self, payload: dict):
        try:
            record, created = self.content_service.create_custom_content(payload, generation_group_id=self.current_generation_group_id,)
            message = (
                f"Konten tersimpan di Library: {record['title']}"
                if created
                else f"Konten sudah tersedia di Library: {record['title']}"
            )
            self.statusBar().showMessage(message, 5000)
            return record
        except Exception as error:
            QMessageBox.warning(
                self,
                "Library Tidak Dapat Menyimpan",
                (
                    "Preview tetap akan dibuka, tetapi konten belum "
                    "berhasil disimpan ke Shared Content Library.\n\n"
                    f"{error}"
                ),
            )
            return None

    def _worksheet_preview(self, worksheet_data: dict):
        record = self._save_to_content_library(worksheet_data)

        generation_group_id = (
            record.get("generation_group_id")
            if record
            else None
        )

        cleanup_callback = None

        if generation_group_id:
            cleanup_callback = lambda group_id=generation_group_id: (
                self.content_service.delete_content_group(group_id)
            )

        dialog = WorksheetPreviewDialog(
            worksheet_data,
            self,
            cleanup_callback=cleanup_callback,
        )
        dialog.exec()

    def _matching_card_preview(self, matching_data: dict):
        record = self._save_to_content_library(matching_data)

        generation_group_id = (
            record.get("generation_group_id")
            if record
            else None
        )

        cleanup_callback = None

        if generation_group_id:
            cleanup_callback = lambda group_id=generation_group_id: (
                self.content_service.delete_content_group(group_id)
            )

        dialog = MatchingCardPreviewDialog(
            matching_data,
            self,
            cleanup_callback=cleanup_callback,
        )
        dialog.exec()

    def _numerasi_matching_card_preview(self, matching_data: dict):
        record = self._save_to_content_library(matching_data)

        generation_group_id = (
            record.get("generation_group_id")
            if record
            else None
        )

        cleanup_callback = None

        if generation_group_id:
            cleanup_callback = lambda group_id=generation_group_id: (
                self.content_service.delete_content_group(group_id)
            )

        dialog = NumerasiMatchingCardPreviewDialog(
            matching_data,
            self,
            cleanup_callback=cleanup_callback,
        )
        dialog.exec()

    def _numerasi_quest_preview(self, quest_data: dict):
        record = self._save_to_content_library(quest_data)

        generation_group_id = (
            record.get("generation_group_id")
            if record
            else None
        )

        cleanup_callback = None

        if generation_group_id:
            cleanup_callback = lambda group_id=generation_group_id: (
                self.content_service.delete_content_group(group_id)
            )

        dialog = NumerasiQuestPreviewDialog(
            quest_data,
            self,
            cleanup_callback=cleanup_callback,
        )
        dialog.exec()

    def _coloring_preview(self, coloring_data: dict,):
        self._save_to_content_library(coloring_data)
        dialog = ColoringPreviewDialog(
            coloring_data,
            self,
        )
        dialog.exec()
    
    def _maze_preview(self, maze_data: dict):
        self._save_to_content_library(maze_data)
        sub_activity = maze_data.get(
            "sub_activity_type",
            "Maze",
        )

        if sub_activity == "Tracing":
            dialog = TracingPreviewDialog(
                maze_data,
                self,
            )
        elif maze_data.get("category") == "Numerasi":
            dialog = NumerasiMazePreviewDialog(
                maze_data,
                self,
            )
        else:
            dialog = PuzzleMazePreviewDialog(
                maze_data,
                self,
            )

        dialog.exec()

    def _number_card_preview(self):
        dialog = FlashcardPreviewDialog(
            start_number=1,
            end_number=50,
            parent=self,
        )
        dialog.exec()

    # STYLE
    def _setup_style(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F5F7FA;
            }
            QWidget#centralWidget {
                background-color: #F5F7FA;
            }

            /* SIDEBAR */
            QFrame#sidebar {
                background-color: #172033;
                border: none;
            }
            QLabel#brand {
                color: #FFFFFF;
                font-size: 26px;
                font-weight: 700;
            }
            QLabel#brandSubtitle {
                color: #9DA8BA;
                font-size: 12px;
            }
            QPushButton#navButton {
                color: #C7D0DE;
                background-color: transparent;
                border: none;
                border-radius: 8px;
                padding: 12px 14px;
                text-align: left;
                font-size: 14px;
            }
            QPushButton#navButton:hover {
                background-color: #222E44;
                color: #FFFFFF;
            }
            QPushButton#navButton:checked {
                background-color: #30415F;
                color: #FFFFFF;
                font-weight: 600;
            }

            /* DASHBOARD */
            QLabel#pageTitle {
                color: #172033;
                font-size: 30px;
                font-weight: 700;
            }
            QLabel#pageSubtitle {
                color: #6B7688;
                font-size: 14px;
            }
            QPushButton#primaryButton {
                color: #FFFFFF;
                background-color: #2F6FED;
                border: none;
                border-radius: 8px;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton#primaryButton:hover {
                background-color: #255ED0;
            }
            QPushButton#primaryButton:pressed {
                background-color: #1E4FAF;
            }
            QFrame#statCard {
                background-color: #FFFFFF;
                border: 1px solid #E3E7ED;
                border-radius: 10px;
            }
            QLabel#statTitle {
                color: #6B7688;
                font-size: 13px;
                font-weight: 600;
            }
            QLabel#statValue {
                color: #172033;
                font-size: 30px;
                font-weight: 700;
            }
            QLabel#statDescription {
                color: #9AA4B2;
                font-size: 12px;
            }
            QFrame#contentCard {
                background-color: #2B2B2B;
                border: 1px solid #E3E7ED;
                border-radius: 10px;
            }
            QLabel#sectionTitle {
                color: #FFFFFF;
                font-size: 17px;
                font-weight: 700;
            }
            QLabel#emptyText {
                color: #FFFFFF;
                font-size: 13px;
            }
            QLabel#emptyTitle {
                color: #FFFFFF;
                font-size: 18px;
                font-weight: 700;
            }

            /* MATERIALS */
            QLabel#pickerTitle {
                color: #FFFFFF;
                font-size: 26px;
                font-weight: 700;
            }
            QFrame#filterCard {
                background-color: #FFFFFF;
                border: 1px solid #E3E7ED;
                border-radius: 10px;
            }
            QLineEdit#searchInput {
                color: #FFFFFF;
                background-color: #F8F9FB;
                border: 1px solid #DCE1E8;
                border-radius: 7px;
                padding: 10px 12px;
                font-size: 13px;
            }
            QLineEdit#searchInput:focus {
                border: 1px solid #2F6FED;
                background-color: #FFFFFF;
            }
            QPushButton#filterButton {
                color: #4D596B;
                background-color: #F8F9FB;
                border: 1px solid #DCE1E8;
                border-radius: 7px;
                padding: 10px 14px;
                font-size: 13px;
            }
            QPushButton#filterButton:hover {
                background-color: #F0F3F7;
            }
            QLabel#emptyTitle {
                color: #FFFFFF;
                font-size: 18px;
                font-weight: 700;
            }
            /* MATERIAL EDITOR */
            QLabel#formLabel {
                color: #FFFFFF;
                font-size: 13px;
                font-weight: 600;
            }
            QLineEdit#formInput,
            QComboBox#formCombo {
                color: #FFFFFF;
                background-color: #2B2B2B;
                border: 1px solid #DCE1E8;
                border-radius: 7px;
                padding: 10px 12px;
                font-size: 13px;
                min-height: 18px;
            }
            QSpinBox#formSpinBox,
            QDoubleSpinBox#formSpinBox {
                color: #FFFFFF;
                background-color: #2B2B2B;
                border: 1px solid #DCE1E8;
                border-radius: 7px;
                padding: 10px 12px;
                font-size: 13px;
                min-height: 18px;
            }
            QSpinBox#formSpinBox:focus,
            QDoubleSpinBox#formSpinBox:focus {
                border: 1px solid #2F6FED;
                background-color: #2B2B2B;
            }
            QLineEdit#formInput {
                placeholder-text-color: #9DA8BA;
            }
            QComboBox#formCombo {
                color: #FFFFFF;
            }
            QComboBox#formCombo QAbstractItemView {
                color: #FFFFFF;
                background-color: #2B2B2B;
                selection-color: #FFFFFF;
                selection-background-color: #30415F;
            }
            QLineEdit#formInput:focus,
            QComboBox#formCombo:focus {
                border: 1px solid #2F6FED;
                background-color: #2B2B2B;
            }
            QComboBox QAbstractItemView {
                background-color: #2B2B2B;
                color: #FFFFFF;
                selection-background-color: #30415F;
                selection-color: #FFFFFF;
            }
            QPushButton#secondaryButton {
                color: #4D596B;
                background-color: #FFFFFF;
                border: 1px solid #DCE1E8;
                border-radius: 8px;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton#secondaryButton:hover {
                background-color: #F5F7FA;
            }
            QPushButton#secondaryButton {
                color: #4D596B;
                background-color: #FFFFFF;
                border: 1px solid #DCE1E8;
                border-radius: 8px;
                padding: 12px 20px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton#secondaryButton:hover {
                background-color: #F5F7FA;
            }
            QPushButton#assetPickerButton {
                color: #172033;
                background-color: #F8F9FB;
                border: 1px solid #DCE1E8;
                border-radius: 7px;
                padding: 4px;
            }
            QPushButton#assetPickerButton:hover {
                background-color: #FFFFFF;
                border: 1px solid #2F6FED;
            }
            QPushButton#assetPickerButton:pressed {
                background-color: #EEF3FF;
            }
            QTextEdit#skillsDisplay {
                background-color: #2B2B2B;
                color: #5CE65C;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }

            /* WORKSHEET EDITOR */
            QLabel#materialInfo {
                color: #4D596B;
                font-size: 13px;
            }
            QTextEdit#formTextEdit {
                color: #172033;
                background-color: #F8F9FB;
                border: 1px solid #DCE1E8;
                border-radius: 7px;
                padding: 10px 12px;
                font-size: 13px;
            }
            QTextEdit#formTextEdit:focus {
                border: 1px solid #2F6FED;
                background-color: #FFFFFF;
            }
        """)

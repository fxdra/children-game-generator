from operator import index

from PySide6.QtCore import Qt, Signal, QSignalBlocker
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QGridLayout,
    QScrollArea,
)

from PySide6.QtWidgets import QAbstractSpinBox

class NumerasiQuestEditor(QWidget):
    back_requested = Signal()
    preview_requested = Signal(dict)

    QUEST_TYPES = {
        "Misi Berburu Angka": "numerasi.quest.hunting_number",
        "Misi Isi Keranjang": "numerasi.quest.basket_counting",
        "Jejak Petualang Angka": "numerasi.quest.number_trail",
    }

    LEVELS = {
    "Mudah": {
        "mission_count": 3,
        "object_count": 5,
        "number_min": 1,
        "number_max": 5,
        "max_checklist_items": 20,
    },
    "Sedang": {
        "mission_count": 4,
        "object_count": 7,
        "number_min": 1,
        "number_max": 7,
        "max_checklist_items": 30,
    },
    "Menantang": {
        "mission_count": 5,
        "object_count": 8,
        "number_min": 1,
        "number_max": 8,
        "max_checklist_items": 40,
    },
}

    OBJECT_CATALOG = {
        "hunting_number": [
            # Angka
            "Angka 1", "Angka 2", "Angka 3", "Angka 4",
            "Angka 5", "Angka 6", "Angka 7", "Angka 8",
            "Angka 9", "Angka 10",

            # Benda di dalam rumah
            "Buku", "Pensil", "Penghapus", "Penggaris",
            "Sendok", "Garpu", "Gelas", "Piring",
            "Botol minum", "Kotak pensil", "Tas",
            "Bantal", "Sepatu", "Sandal", "Topi",

            # Benda dan bentuk di sekitar
            "Bola", "Balok", "Kubus", "Mobil mainan",
            "Boneka", "Buku cerita", "Kartu angka",
            "Bunga", "Daun", "Ranting",
            "Batu besar", "Bintang", "Lingkaran",
            "Segitiga", "Persegi", "Persegi panjang",

            # Hewan dan alam
            "Kucing", "Burung", "Kupu-kupu",
            "Semut", "Ikan", "Pohon",
        ],

        "basket_counting": [
            # Buah dan makanan
            "Apel", "Pisang", "Jeruk", "Mangga",
            "Anggur", "Stroberi", "Tomat", "Wortel",
            "Jagung", "Roti",

            # Alat tulis
            "Pensil", "Penghapus", "Krayon",
            "Spidol", "Penggaris", "Kertas lipat",
            "Kartu angka", "Buku kecil",

            # Mainan
            "Balok merah", "Balok biru", "Balok kuning",
            "Kubus", "Bola kecil", "Mobil mainan",
            "Boneka kecil", "Mainan hewan",
            "Puzzle potongan", "Gelang mainan",

            # Benda rumah tangga
            "Sendok plastik", "Gelas plastik",
            "Piring plastik", "Tutup botol besar",
            "Kaus kaki", "Bola kain",
            "Jepit pakaian", "Kotak kecil",

            # Benda alam
            "Daun", "Bunga", "Batu besar",
            "Ranting pendek", "Kulit kerang besar",
        ],

        "number_trail": [
            # Angka
            "Angka 1", "Angka 2", "Angka 3",
            "Angka 4", "Angka 5", "Angka 6",
            "Angka 7", "Angka 8", "Angka 9",
            "Angka 10", "Angka 11", "Angka 12",
            "Angka 13", "Angka 14", "Angka 15",
            "Angka 16", "Angka 17", "Angka 18",
            "Angka 19", "Angka 20",

            # Bentuk geometri
            "Lingkaran", "Segitiga", "Persegi",
            "Persegi panjang", "Bintang", "Oval",
            "Belah ketupat", "Trapesium",

            # Pola dan penanda
            "Titik satu", "Titik dua", "Titik tiga",
            "Titik empat", "Titik lima",
            "Pola merah", "Pola biru",
            "Pola kuning", "Pola hijau",

            # Objek penanda perjalanan
            "Bola", "Balok", "Daun", "Bunga",
            "Buku", "Pensil", "Mobil mainan",
            "Kartu angka",
        ],
    }

    def __init__(self):
        super().__init__()

        self.setObjectName("numerasiQuestEditor")

        self.material_data = {}
        self.missions = []
        self.current_mission_index = -1
        self._loading_mission = False

        self._setup_ui()

    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 16)
        main_layout.setSpacing(12)

        # MAIN SCROLL AREA
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        scroll_content = QWidget()
        scroll_content.setObjectName("questScrollContent")

        content_layout = QVBoxLayout(scroll_content)
        content_layout.setContentsMargins(4, 4, 12, 12)
        content_layout.setSpacing(16)

        # INFORMASI AKTIVITAS
        info_card = QFrame()
        info_card.setObjectName("contentCard")

        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(24, 20, 24, 20)

        self.material_info = QLabel()
        self.material_info.setObjectName("materialInfo")

        info_layout.addWidget(self.material_info)
        content_layout.addWidget(info_card)
     
        # PENGATURAN AKTIVITAS
        settings_card = QFrame()
        settings_card.setObjectName("contentCard")

        settings_layout = QGridLayout(settings_card)
        settings_layout.setContentsMargins(24, 22, 24, 22)
        settings_layout.setHorizontalSpacing(18)
        settings_layout.setVerticalSpacing(14)

        # Judul Quest
        self.activity_title_input = QLineEdit()
        self.activity_title_input.setObjectName("formInput")
        self.activity_title_input.setPlaceholderText(
            "Contoh: Petualangan Mencari Angka"
        )

        # Subjenis
        self.quest_type_combo = QComboBox()
        self.quest_type_combo.setObjectName("formCombo")
        self.quest_type_combo.addItems(self.QUEST_TYPES.keys())

        # Target usia
        self.age_input = QLineEdit()
        self.age_input.setObjectName("formInput")
        self.age_input.setPlaceholderText("Contoh: 4–6 tahun")

        # Tingkat kesulitan
        self.level_combo = QComboBox()
        self.level_combo.setObjectName("formCombo")
        self.level_combo.addItems(self.LEVELS.keys())
        self.level_combo.currentTextChanged.connect(
            self._apply_level_defaults
        )

        # Jumlah misi
        self.mission_count_input = QSpinBox()
        self.mission_count_input.setObjectName("formSpinBox")
        self.mission_count_input.setRange(1, 10)
        self.mission_count_input.setButtonSymbols(
            QAbstractSpinBox.NoButtons
        )

        # Jumlah objek
        self.object_count_input = QSpinBox()
        self.object_count_input.setObjectName("formSpinBox")
        self.object_count_input.setRange(1, 30)
        self.object_count_input.setButtonSymbols(
            QAbstractSpinBox.NoButtons
        )

        # Rentang angka
        self.number_min_input = QSpinBox()
        self.number_min_input.setObjectName("formSpinBox")
        self.number_min_input.setRange(1, 100)
        self.number_min_input.setButtonSymbols(
            QAbstractSpinBox.NoButtons
        )

        self.number_max_input = QSpinBox()
        self.number_max_input.setObjectName("formSpinBox")
        self.number_max_input.setRange(1, 100)
        self.number_max_input.setButtonSymbols(
            QAbstractSpinBox.NoButtons
        )

        number_range_widget = QWidget()
        number_range_layout = QHBoxLayout(number_range_widget)
        number_range_layout.setContentsMargins(0, 0, 0, 0)
        number_range_layout.setSpacing(10)

        range_separator = QLabel("sampai")
        range_separator.setAlignment(Qt.AlignCenter)

        number_range_layout.addWidget(self.number_min_input, 1)
        number_range_layout.addWidget(range_separator)
        number_range_layout.addWidget(self.number_max_input,1)

        # Kolom kiri
        settings_layout.addWidget(
            self._create_label("Judul Quest"), 0, 0
        )
        settings_layout.addWidget(
            self.activity_title_input, 1, 0
        )

        settings_layout.addWidget(
            self._create_label("Quest"), 0, 1
        )
        settings_layout.addWidget(
            self.quest_type_combo, 1, 1
        )

        settings_layout.addWidget(
            self._create_label("Target Usia"), 2, 0
        )
        settings_layout.addWidget(
            self.age_input, 3, 0
        )

        settings_layout.addWidget(
            self._create_label("Level"), 2, 1
        )
        settings_layout.addWidget(
            self.level_combo, 3, 1
        )

        settings_layout.addWidget(
            self._create_label("Jumlah Misi"), 4, 0
        )
        settings_layout.addWidget(
            self.mission_count_input, 5, 0
        )

        settings_layout.addWidget(
            self._create_label("Jumlah Objek per Misi"), 4, 1
        )
        settings_layout.addWidget(
            self.object_count_input, 5, 1
        )

        settings_layout.addWidget(
            self._create_label("Rentang Angka"), 6, 0
        )
        settings_layout.addWidget(
            number_range_widget, 7, 0, 1, 2
        )

        # Generate
        self.generate_button = QPushButton("Generate Misi")
        self.generate_button.setObjectName("primaryButton")
        self.generate_button.setCursor(Qt.PointingHandCursor)
        self.generate_button.clicked.connect(self._generate_missions)

        settings_layout.addWidget(
            self.generate_button, 8, 0, 1, 2
        )

        settings_layout.setColumnStretch(0, 1)
        settings_layout.setColumnStretch(1, 1)

        content_layout.addWidget(settings_card)
   
        # EDITOR MISI
        mission_card = QFrame()
        mission_card.setObjectName("contentCard")

        mission_layout = QVBoxLayout(mission_card)
        mission_layout.setContentsMargins(24, 22, 24, 22)
        mission_layout.setSpacing(18)

        mission_title = QLabel("Pengaturan Misi")
        mission_title.setObjectName("sectionTitle")

        mission_description = QLabel(
            "Pilih misi untuk mengubah instruksi dan objek pencariannya."
        )
        mission_description.setObjectName("pageSubtitle")

        mission_layout.addWidget(mission_title)
        mission_layout.addWidget(mission_description)

        editor_layout = QHBoxLayout()
        editor_layout.setSpacing(20)

        # DAFTAR MISI
        self.mission_list = QListWidget()
        self.mission_list.setObjectName("missionList")
        self.mission_list.setFixedWidth(220)
        self.mission_list.setMinimumHeight(300)
        self.mission_list.currentRowChanged.connect(
            self._mission_selected
        )

        editor_layout.addWidget(self.mission_list)

        # FORM DETAIL MISI
        form_container = QWidget()
        form_layout = QVBoxLayout(form_container)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(8)

        # Judul
        form_layout.addWidget(
            self._create_label("Judul Misi")
        )

        self.mission_title_input = QLineEdit()
        self.mission_title_input.setObjectName("formInput")
        self.mission_title_input.setPlaceholderText(
            "Contoh: Temukan Benda"
        )
        form_layout.addWidget(self.mission_title_input)

        # Instruksi
        form_layout.addWidget(
            self._create_label("Instruksi Misi")
        )

        self.mission_instruction_input = QTextEdit()
        self.mission_instruction_input.setObjectName("formTextEdit")
        self.mission_instruction_input.setMinimumHeight(90)
        self.mission_instruction_input.setPlaceholderText(
            "Tuliskan instruksi pencarian untuk anak."
        )
        form_layout.addWidget(self.mission_instruction_input)

        # Objek
        form_layout.addWidget(
            self._create_label("Benda / Objek Pencarian")
        )

        self.mission_objects_input = QTextEdit()
        self.mission_objects_input.setObjectName("formTextEdit")
        self.mission_objects_input.setMinimumHeight(110)
        self.mission_objects_input.setPlaceholderText(
            "Masukkan satu objek per baris."
        )
        form_layout.addWidget(self.mission_objects_input)

        # Panduan orang tua
        form_layout.addWidget(
            self._create_label("Panduan Orang Tua")
        )

        self.parent_guide_input = QTextEdit()
        self.parent_guide_input.setObjectName("formTextEdit")
        self.parent_guide_input.setMinimumHeight(90)
        self.parent_guide_input.setPlaceholderText(
            "Panduan orang tua untuk mendampingi misi ini."
        )
        form_layout.addWidget(self.parent_guide_input)

        form_layout.addStretch()

        editor_layout.addWidget(form_container, 1)

        mission_layout.addLayout(editor_layout)

        content_layout.addWidget(mission_card)
        content_layout.addStretch()

        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area, 1)

        # FOOTER
        footer_layout = QHBoxLayout()
        footer_layout.setSpacing(12)

        back_button = QPushButton("← Kembali")
        back_button.setObjectName("secondaryButton")
        back_button.setCursor(Qt.PointingHandCursor)
        back_button.clicked.connect(self.back_requested.emit)

        preview_button = QPushButton("Preview Quest →")
        preview_button.setObjectName("primaryButton")
        preview_button.setCursor(Qt.PointingHandCursor)
        preview_button.clicked.connect(self._preview)

        footer_layout.addWidget(back_button)
        footer_layout.addStretch()
        footer_layout.addWidget(preview_button)

        main_layout.addLayout(footer_layout)

        self._apply_level_defaults(
            self.level_combo.currentText()
        )

        self._setup_quest_style()

    def _create_label(self, text: str):
        label = QLabel(text)
        label.setObjectName("formLabel")
        return label

    def set_material_data(self, material_data: dict):
        self.material_data = dict(material_data or {})

        title = self.material_data.get("title", "")
        category = self.material_data.get("category", "")
        age = self.material_data.get("age", "")
        activity_type = self.material_data.get(
            "activity_type", "Quest"
        )

        self.material_info.setText(
            f"<b>{title}</b>  •  {category}  •  {age}  •  {activity_type}"
        )

        self.activity_title_input.setText(
            title or "Petualangan Numerasi"
        )

        self.age_input.setText(str(age))

    def _apply_level_defaults(self, level: str):
        config = self.LEVELS.get(level)

        if not config:
            return

        self.mission_count_input.setValue(
            config["mission_count"]
        )
        self.object_count_input.setValue(
            config["object_count"]
        )
        self.number_min_input.setValue(
            config["number_min"]
        )
        self.number_max_input.setValue(
            config["number_max"]
        )

    def _generate_missions(self):
        quest_type = self.quest_type_combo.currentText()
        mission_count = self.mission_count_input.value()
        object_count = self.object_count_input.value()

        subtype = self.QUEST_TYPES[quest_type]
        catalog_key = subtype.split(".")[-1]

        catalog = self.OBJECT_CATALOG.get(catalog_key, [])

        if not catalog:
            QMessageBox.warning(
                self,
                "Generator Tidak Tersedia",
                "Katalog objek untuk subjenis Quest ini belum tersedia.",
            )
            return

        number_min = self.number_min_input.value()
        number_max = self.number_max_input.value()

        if number_min > number_max:
            QMessageBox.warning(
                self,
                "Rentang Angka Tidak Valid",
                "Angka minimum tidak boleh lebih besar dari angka maksimum.",
            )
            return

        if object_count > len(catalog):
            QMessageBox.warning(
                self,
                "Jumlah Objek Tidak Valid",
                f"Katalog hanya memiliki {len(catalog)} objek berbeda.",
            )
            return

        missions = []

        for index in range(mission_count):
            objects = self._build_mission_objects(
                catalog,
                object_count,
                number_min,
                number_max,
                index,
                catalog_key,
            )

            missions.append({
                "mission_number": index + 1,
                "title": f"Misi {index + 1}",
                "instruction": self._default_instruction(
                    catalog_key, objects, index,
                ),
                "objects": objects,
                "parent_guide": self._default_parent_guide(
                    catalog_key,
                    index,
                ),
            })

        self._set_missions(missions)

    def _build_mission_objects(
        self,
        catalog,
        object_count,
        number_min,
        number_max,
        mission_index,
        catalog_key,
    ):
        available = list(catalog)

        # Angka mengikuti rentang yang dipilih pengguna.
        if catalog_key == "hunting_number":
            available = [
                f"Angka {number}"
                for number in range(number_min, number_max + 1)
            ] + [
                item for item in catalog
                if not item.startswith("Angka ")
            ]

        elif catalog_key == "number_trail":
            available = [
                f"Angka {number}"
                for number in range(number_min, number_max + 1)
            ] + [
                item for item in catalog
                if not item.startswith("Angka ")
            ]

        # Geser urutan objek agar misi tidak identik.
        offset = mission_index * object_count
        rotated = available[offset:] + available[:offset]

        return rotated[:object_count]

    def _default_instruction(self, catalog_key, objects, mission_index):
        instructions = {
            "hunting_number": [
                "Yuk, amati benda-benda di sekitarmu. Temukan benda yang sesuai dengan daftar!",
                "Sekarang, lanjutkan pencarianmu! Cari benda berikutnya yang ada dalam daftar.",
                "Ayo, temukan benda-benda yang masih tersisa. Periksa daftar agar tidak ada yang terlewat.",
                "Jelajahi area sekitarmu dan temukan benda berikutnya. Beri tanda centang jika berhasil!",
                "Ayo selesaikan petualangan berburu benda ini. Temukan semua objek yang belum dicentang!",
            ],

            "basket_counting": [
                "Yuk, ambil benda yang ada dalam daftar dan masukkan ke dalam keranjang satu per satu!",
                "Sekarang, kumpulkan benda berikutnya. Hitung setiap benda saat memasukkannya ke keranjang!",
                "Ayo lanjutkan mengisi keranjang. Perhatikan jumlah benda yang sudah kamu kumpulkan!",
                "Cari benda yang masih tersisa dan masukkan ke keranjang. Jangan lupa menghitungnya!",
                "Selesaikan misi mengumpulkan benda. Hitung kembali semua benda di dalam keranjang!",
            ],

            "number_trail": [
                "Yuk, temukan angka atau bentuk pertama dalam daftar dan ikuti urutannya!",
                "Sekarang, lanjutkan jejakmu. Temukan angka atau bentuk berikutnya sesuai urutan!",
                "Ayo terus ikuti jejak angka dan bentuk. Perhatikan urutannya agar tidak terlewat!",
                "Temukan angka atau bentuk selanjutnya. Periksa kembali urutan yang sudah kamu ikuti!",
                "Selesaikan petualangan jejak angka dan bentuk. Pastikan semua sudah ditemukan!",
            ],
        }

        selected = instructions.get(
            catalog_key,
            instructions["hunting_number"],
        )

        return selected[mission_index % len(selected)]

    def _default_parent_guide(self, catalog_key, mission_index):
        guides = {
            "hunting_number": [
                "Ajak anak mengamati lingkungan sekitar. Bacakan nama benda yang harus ditemukan, lalu biarkan anak mencoba mencarinya sendiri.",

                "Minta anak memperhatikan bentuk dan warna benda. Berikan satu petunjuk sederhana jika anak belum berhasil menemukannya.",

                "Ajak anak mencari benda di area yang berbeda. Dampingi pergerakannya dan pastikan benda yang dicari aman dijangkau.",

                "Berikan kesempatan kepada anak untuk memilih benda yang ingin dicari terlebih dahulu. Apresiasi setiap usaha yang dilakukan.",

                "Setelah benda ditemukan, ajak anak menyebutkan nama benda tersebut dan menghitung jumlahnya jika memungkinkan.",

                "Ajak anak mengingat kembali benda yang sudah ditemukan. Berikan petunjuk ringan untuk benda yang masih belum ditemukan.",
            ],

            "basket_counting": [
                "Tunjukkan keranjang atau wadah yang akan digunakan. Berikan contoh memasukkan satu benda sambil menghitung bersama anak.",

                "Ajak anak mengambil benda satu per satu. Minta anak menyebutkan jumlah benda yang dimasukkan ke dalam keranjang.",

                "Dampingi anak menghitung benda secara perlahan. Pastikan setiap benda dihitung satu kali agar tidak terlewat.",

                "Jika anak mengalami kesulitan menghitung, keluarkan benda dari keranjang dan ajak anak menghitungnya kembali bersama-sama.",

                "Ajak anak membandingkan jumlah benda yang sudah dikumpulkan. Gunakan pertanyaan sederhana seperti 'Ada berapa benda di keranjang?'.",

                "Berikan kesempatan kepada anak untuk menyelesaikan pengumpulan benda secara mandiri. Bantu hanya jika diperlukan.",
            ],

            "number_trail": [
                "Ajak anak mengenali angka atau bentuk yang menjadi titik awal. Berikan contoh urutan pertama sebelum anak melanjutkan.",

                "Minta anak menemukan angka berikutnya. Bacakan angka secara perlahan jika anak belum mengenalinya.",

                "Dampingi anak mengikuti urutan angka satu per satu. Hindari memberikan terlalu banyak instruksi sekaligus.",

                "Ajak anak menyebutkan angka yang sedang ditemukan. Berikan waktu agar anak dapat mengamati sebelum memilih.",

                "Jika anak melewatkan urutan, arahkan kembali ke langkah sebelumnya tanpa menyalahkan atau terburu-buru.",

                "Setelah jalur selesai, ajak anak mengulang urutan angka bersama-sama sebagai penguatan.",
            ],
        }

        selected_guides = guides.get(catalog_key, guides["hunting_number"])

        return selected_guides[mission_index % len(selected_guides)]

    def _set_missions(self, missions):
        self._save_current_mission()

        self.missions = missions
        self.current_mission_index = -1

        blocker = QSignalBlocker(self.mission_list)

        self.mission_list.clear()

        for mission in self.missions:
            self.mission_list.addItem(
                f"Misi {mission['mission_number']} - "
                f"{mission['title']}"
            )

        del blocker

        if self.missions:
            self.mission_list.setCurrentRow(0)

    def _mission_selected(self, row):
        if row < 0 or row >= len(self.missions):
            return

        self._save_current_mission()

        self.current_mission_index = row
        mission = self.missions[row]

        self._loading_mission = True

        self.mission_title_input.setText(
            mission.get("title", "")
        )

        self.mission_instruction_input.setPlainText(
            mission.get("instruction", "")
        )

        self.mission_objects_input.setPlainText(
            "\n".join(mission.get("objects", []))
        )

        self.parent_guide_input.setPlainText(
            mission.get("parent_guide", "")
        )

        self._loading_mission = False

    def _save_current_mission(self):
        if self._loading_mission:
            return

        index = self.current_mission_index

        if index < 0 or index >= len(self.missions):
            return

        mission = self.missions[index]

        mission["title"] = (
            self.mission_title_input.text().strip()
        )

        mission["instruction"] = (
            self.mission_instruction_input.toPlainText().strip()
        )

        mission["objects"] = [
            item.strip()
            for item in self.mission_objects_input.toPlainText().splitlines()
            if item.strip()
        ]

        mission["parent_guide"] = (
            self.parent_guide_input.toPlainText().strip()
        )

        item = self.mission_list.item(index)

        if item:
            item.setText(
                f"Misi {index + 1} - {mission['title'] or 'Tanpa Judul'}"
            )

    def _preview(self):
        self._save_current_mission()

        activity_title = (
            self.activity_title_input.text().strip()
        )

        if not activity_title:
            QMessageBox.warning(
                self,
                "Data Belum Lengkap",
                "Judul Quest wajib diisi.",
            )
            self.activity_title_input.setFocus()
            return

        if not self.missions:
            QMessageBox.warning(
                self,
                "Misi Belum Dibuat",
                "Tekan Generate Misi terlebih dahulu.",
            )
            return

        for index, mission in enumerate(self.missions):
            if not mission["title"]:
                QMessageBox.warning(
                    self,
                    "Judul Misi Kosong",
                    f"Judul Misi {index + 1} wajib diisi.",
                )
                return

            if not mission["instruction"]:
                QMessageBox.warning(
                    self,
                    "Instruksi Kosong",
                    f"Instruksi Misi {index + 1} wajib diisi.",
                )
                return

            if not mission["objects"]:
                QMessageBox.warning(
                    self,
                    "Objek Belum Diisi",
                    f"Misi {index + 1} harus memiliki objek pencarian.",
                )
                return

        quest_type = self.quest_type_combo.currentText()

        quest_data = {
            **self.material_data,
            "activity_title": activity_title,
            "quest_type": quest_type,
            "quest_subtype": self.QUEST_TYPES[quest_type],
            "age": self.age_input.text().strip(),
            "difficulty": self.level_combo.currentText(),
            "mission_count": len(self.missions),
            "object_count": self.object_count_input.value(),
            "number_min": self.number_min_input.value(),
            "number_max": self.number_max_input.value(),
            "missions": self.missions,
        }

        for index, mission in enumerate(self.missions):
            if not mission.get("parent_guide", "").strip():
                QMessageBox.warning(
                    self,
                    "Panduan Orang Tua Kosong",
                    f"Panduan Orang Tua Misi {index + 1} wajib diisi.",
                )
                return

        self.preview_requested.emit(quest_data)

    def reset_form(self):
        self.material_data = {}
        self.missions = []
        self.current_mission_index = -1

        self.material_info.clear()
        self.activity_title_input.clear()
        self.age_input.clear()

        self.quest_type_combo.setCurrentIndex(0)
        self.level_combo.setCurrentIndex(0)

        self.mission_count_input.setValue(3)
        self.object_count_input.setValue(5)
        self.number_min_input.setValue(1)
        self.number_max_input.setValue(5)

        self.mission_list.clear()
        self.mission_title_input.clear()
        self.mission_instruction_input.clear()
        self.mission_objects_input.clear()
        self.parent_guide_input.clear()
    
    def _setup_quest_style(self):
        self.setStyleSheet("""
            /* BACKGROUND */
            QWidget#numerasiQuestEditor,
            QWidget#questScrollContent {
                background-color: #F5F7FA;
            }

            /* CARD */
            QFrame#contentCard {
                background-color: #2B2B2B;
                border: 1px solid #3A3A3A;
                border-radius: 10px;
            }

            /* LABEL */
            QLabel#sectionTitle {
                color: #FFFFFF;
                font-size: 17px;
                font-weight: 700;
            }

            QLabel#formLabel {
                color: #FFFFFF;
                font-size: 13px;
                font-weight: 600;
            }

            QLabel#materialInfo {
                color: #D0D5DD;
                font-size: 13px;
            }

            QLabel#pageSubtitle {
                color: #9DA8BA;
                font-size: 13px;
            }

            /* LINE EDIT, COMBOBOX, SPINBOX */
            QLineEdit#formInput,
            QComboBox#formCombo {
                color: #FFFFFF;
                background-color: #2B2B2B;
                border: 1px solid #606060;
                border-radius: 7px;
                padding: 9px 12px;
                min-height: 20px;
                font-size: 13px;
            }

            QLineEdit#formInput:focus,
            QComboBox#formCombo:focus {
                border: 1px solid #2F6FED;
                background-color: #303030;
            }

            /* COMBOBOX DROPDOWN */
            QComboBox#formCombo QAbstractItemView {
                color: #FFFFFF;
                background-color: #2B2B2B;
                selection-color: #FFFFFF;
                selection-background-color: #30415F;
                border: 1px solid #606060;
            }

            /* TEXT EDIT */
            QTextEdit#formTextEdit {
                color: #FFFFFF;
                background-color: #2B2B2B;
                border: 1px solid #606060;
                border-radius: 7px;
                padding: 10px;
                font-size: 13px;
            }

            QTextEdit#formTextEdit:focus {
                border: 1px solid #2F6FED;
                background-color: #303030;
            }

            /* MISSION LIST */
            QListWidget#missionList {
                color: #FFFFFF;
                background-color: #2B2B2B;
                border: 1px solid #454545;
                border-radius: 7px;
                padding: 6px;
                outline: none;
            }

            QListWidget#missionList::item {
                padding: 12px 8px;
                border-radius: 5px;
            }

            QListWidget#missionList::item:hover {
                background-color: #383838;
            }

            QListWidget#missionList::item:selected {
                color: #FFFFFF;
                background-color: #2F6FED;
            }

            /* SCROLL AREA */
            QScrollArea {
                background-color: #F5F7FA;
                border: none;
            }

            QScrollBar:vertical {
                background-color: #E5E7EB;
                width: 9px;
                margin: 0;
                border: none;
            }

            QScrollBar::handle:vertical {
                background-color: #8995A5;
                border-radius: 4px;
                min-height: 35px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #667085;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)

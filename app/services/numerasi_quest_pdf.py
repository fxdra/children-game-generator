from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics


class NumerasiQuestPDFService:
    PAGE_WIDTH, PAGE_HEIGHT = A4

    MARGIN = 18 * mm
    MAX_CHECKLIST_ITEMS = 40

    NAVY = colors.HexColor("#172033")
    BLUE = colors.HexColor("#2F6FED")
    LIGHT_BLUE = colors.HexColor("#EEF3FF")
    TEXT = colors.HexColor("#344054")
    MUTED = colors.HexColor("#667085")
    BORDER = colors.HexColor("#DCE1E8")
    LIGHT_BG = colors.HexColor("#F8F9FB")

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

    @staticmethod
    def _wrap_text(pdf, text, max_width, font_name, font_size):
        words = str(text or "").split()

        if not words:
            return []

        lines = []
        current_line = ""

        for word in words:
            candidate = f"{current_line} {word}".strip()

            if (
                current_line
                and pdf.stringWidth(
                    candidate, font_name, font_size
                ) > max_width
            ):
                lines.append(current_line)
                current_line = word
            else:
                current_line = candidate

        if current_line:
            lines.append(current_line)

        return lines

    @classmethod
    def _draw_wrapped(
        cls,
        pdf,
        text,
        x,
        y,
        max_width,
        font_name="Helvetica",
        font_size=9,
        leading=13,
        color=None,
    ):
        lines = cls._wrap_text(
            pdf, text, max_width, font_name, font_size
        )

        pdf.setFont(font_name, font_size)

        if color:
            pdf.setFillColor(color)

        for line in lines:
            pdf.drawString(x, y, line)
            y -= leading

        return y

    @classmethod
    def generate(cls, quest_data: dict, output_path: str):
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        missions = quest_data.get("missions") or []

        if not missions:
            raise ValueError("Quest belum memiliki misi.")

        objects = cls._unique_objects(missions)

        if not objects:
            raise ValueError("Daftar objek pencarian masih kosong.")

        if len(objects) > cls.MAX_CHECKLIST_ITEMS:
            raise ValueError(
                "Checklist memiliki terlalu banyak objek unik. "
                f"Maksimal {cls.MAX_CHECKLIST_ITEMS} objek."
            )

        pdf = canvas.Canvas(
            str(output_file),
            pagesize=A4,
        )

        cls._draw_child_page(
            pdf,
            quest_data,
            objects,
        )

        pdf.showPage()

        cls._draw_parent_page(
            pdf,
            quest_data,
        )

        pdf.showPage()
        pdf.save()

        return str(output_file)

    @classmethod
    def _draw_header(cls, pdf, title, subtitle):
        width, height = cls.PAGE_WIDTH, cls.PAGE_HEIGHT

        pdf.setFillColor(cls.BLUE)
        pdf.roundRect(
            cls.MARGIN,
            height - 48 * mm,
            width - 2 * cls.MARGIN,
            34 * mm,
            4 * mm,
            fill=1,
            stroke=0,
        )

        pdf.setFillColor(colors.white)
        pdf.setFont("Helvetica-Bold", 19)
        pdf.drawCentredString(
            width / 2,
            height - 29 * mm,
            title,
        )

        pdf.setFont("Helvetica", 9)
        pdf.drawCentredString(
            width / 2,
            height - 39 * mm,
            subtitle,
        )

    @classmethod
    def _draw_child_page(cls, pdf, quest_data, objects):
        width, height = cls.PAGE_WIDTH, cls.PAGE_HEIGHT
        margin = cls.MARGIN

        title = quest_data.get(
            "activity_title", "Petualangan Angka"
        )

        cls._draw_header(
            pdf,
            str(title).upper(),
            "Ayo temukan semua benda dalam daftar!",
        )

        age = quest_data.get("age", "-")
        difficulty = quest_data.get("difficulty", "-")

        pdf.setFillColor(cls.TEXT)
        pdf.setFont("Helvetica", 9)
        pdf.drawString(
            margin,
            height - 60 * mm,
            f"Usia: {age}",
        )
        pdf.drawRightString(
            width - margin,
            height - 60 * mm,
            f"Tingkat: {difficulty}",
        )

        instruction = (
            "Cari benda-benda berikut di sekitarmu. "
            "Jika berhasil menemukannya, beri tanda centang!"
        )

        cls._draw_wrapped(
            pdf,
            instruction,
            margin,
            height - 72 * mm,
            width - 2 * margin,
            font_size=9,
            leading=13,
            color=cls.TEXT,
        )

        top_y = height - 91 * mm
        bottom_y = 45 * mm

        columns = 2
        rows = (len(objects) + columns - 1) // columns
        row_height = min(
            23 * mm,
            (top_y - bottom_y) / max(rows, 1),
        )

        column_width = (width - 2 * margin) / columns

        for index, item in enumerate(objects):
            column = index % columns
            row = index // columns

            x = margin + column * column_width
            y = top_y - row * row_height

            pdf.setStrokeColor(cls.BLUE)
            pdf.setLineWidth(1.2)
            pdf.roundRect(
                x,
                y - 4 * mm,
                5 * mm,
                5 * mm,
                0.8 * mm,
                fill=0,
                stroke=1,
            )

            pdf.setFillColor(cls.TEXT)
            pdf.setFont("Helvetica", 9)

            max_text_width = column_width - 13 * mm
            lines = cls._wrap_text(
                pdf,
                item,
                max_text_width,
                "Helvetica",
                9,
            )

            # Sejajarkan titik tengah visual teks dengan checkbox.
            ascent, descent = pdfmetrics.getAscentDescent(
                "Helvetica", 9
            )

            checkbox_center_y = y - (1.5 * mm)
            text_center_offset = (ascent + descent) / 2

            text_baseline_y = (
                checkbox_center_y - text_center_offset
            )

            for line_index, line in enumerate(lines[:2]):
                pdf.drawString(
                    x + 9 * mm,
                    text_baseline_y - line_index * 4 * mm,
                    line,
                )

        # Footer
        footer_y = 25 * mm

        pdf.setStrokeColor(cls.BORDER)
        pdf.line(
            margin,
            footer_y + 8 * mm,
            width - margin,
            footer_y + 8 * mm,
        )

        pdf.setFillColor(cls.TEXT)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(
            margin,
            footer_y,
            "NAMA:",
        )

        pdf.line(
            margin + 15 * mm,
            footer_y - 1,
            width * 0.52,
            footer_y - 1,
        )

        pdf.drawRightString(
            width - margin,
            footer_y,
            f"OBJEK DITEMUKAN: ____ / {len(objects)}",
        )

    @classmethod
    def _draw_parent_page(cls, pdf, quest_data):
        width, height = cls.PAGE_WIDTH, cls.PAGE_HEIGHT
        margin = cls.MARGIN

        cls._draw_header(
            pdf,
            "PANDUAN ORANG TUA",
            "Petunjuk mendampingi aktivitas Numerasi Quest",
        )

        age = quest_data.get("age", "-")
        difficulty = quest_data.get("difficulty", "-")
        quest_type = quest_data.get("quest_type", "-")

        y = height - 60 * mm

        pdf.setFillColor(cls.TEXT)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(
            margin,
            y,
            f"Jenis Quest: {quest_type}",
        )
        pdf.drawRightString(
            width - margin,
            y,
            f"Usia: {age} | Kesulitan: {difficulty}",
        )

        y -= 10 * mm

        # Tujuan pembelajaran
        pdf.setFillColor(cls.NAVY)
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(margin, y, "Tujuan Pembelajaran")
        y -= 6 * mm

        goals = [
            "Mengenali angka dan memahami jumlah benda.",
            "Melatih observasi dan kemampuan mengelompokkan objek.",
            "Melatih kemampuan mengikuti instruksi sederhana.",
        ]

        for goal in goals:
            y = cls._draw_wrapped(
                pdf,
                f"- {goal}",
                margin + 3 * mm,
                y,
                width - 2 * margin - 6 * mm,
                font_size=8.5,
                leading=11,
                color=cls.TEXT,
            )

        y -= 3 * mm

        # Persiapan
        pdf.setFillColor(cls.NAVY)
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(margin, y, "Persiapan")
        y -= 6 * mm

        preparation = (
            "Pastikan objek pencarian tersedia dan aman dijangkau anak. "
            "Pilih area yang nyaman, tidak terlalu ramai, dan bebas "
            "dari benda berbahaya."
        )

        y = cls._draw_wrapped(
            pdf,
            preparation,
            margin + 3 * mm,
            y,
            width - 2 * margin - 6 * mm,
            font_size=8.5,
            leading=11,
            color=cls.TEXT,
        )

        y -= 3 * mm

        # Cara mendampingi
        pdf.setFillColor(cls.NAVY)
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(margin, y, "Cara Mendampingi")
        y -= 6 * mm

        guidance = (
            "Bacakan satu instruksi dalam satu waktu. Berikan contoh "
            "jika diperlukan, dampingi anak mencari objek, dan beri "
            "waktu istirahat apabila anak mulai lelah. Tidak perlu "
            "membandingkan kecepatan anak dengan orang lain."
        )

        y = cls._draw_wrapped(
            pdf,
            guidance,
            margin + 3 * mm,
            y,
            width - 2 * margin - 6 * mm,
            font_size=8.5,
            leading=11,
            color=cls.TEXT,
        )

        y -= 5 * mm

        # Daftar misi dalam dua kolom
        pdf.setFillColor(cls.NAVY)
        pdf.setFont("Helvetica-Bold", 11)
        pdf.drawString(margin, y, "Panduan Setiap Misi")
        y -= 7 * mm

        missions = quest_data.get("missions", [])
        column_gap = 5 * mm
        column_width = (
            width - 2 * margin - column_gap
        ) / 2

        column_y = [y, y]

        for index, mission in enumerate(missions):
            column = index % 2
            x = margin + column * (column_width + column_gap)

            title = mission.get(
                "title", f"Misi {index + 1}"
            )
            instruction = mission.get("instruction", "")
            parent_guide = mission.get("parent_guide", "")

            title_lines = cls._wrap_text(
                pdf,
                title,
                column_width - 8 * mm,
                "Helvetica-Bold",
                8.5,
            )
            instruction_lines = cls._wrap_text(
                pdf,
                instruction,
                column_width - 8 * mm,
                "Helvetica",
                7.5,
            )
            guide_lines = cls._wrap_text(
                pdf,
                parent_guide,
                column_width - 8 * mm,
                "Helvetica",
                7.5,
            )

            card_height = (
                8 * mm
                + len(title_lines) * 10
                + len(instruction_lines) * 9
                + len(guide_lines) * 9
                + 5 * mm
            )

            card_top = column_y[column]
            card_bottom = card_top - card_height

            if card_bottom < 13 * mm:
                raise ValueError(
                    "Panduan orang tua terlalu panjang untuk satu "
                    "halaman. Kurangi jumlah misi atau ringkas "
                    "instruksi dan panduan orang tua."
                )

            pdf.setFillColor(cls.LIGHT_BG)
            pdf.setStrokeColor(cls.BORDER)
            pdf.roundRect(
                x,
                card_bottom,
                column_width,
                card_height,
                2 * mm,
                fill=1,
                stroke=1,
            )

            text_x = x + 4 * mm
            text_y = card_top - 5 * mm

            pdf.setFillColor(cls.BLUE)
            pdf.setFont("Helvetica-Bold", 8.5)

            for line in title_lines:
                pdf.drawString(text_x, text_y, line)
                text_y -= 10

            text_y -= 2

            pdf.setFillColor(cls.TEXT)
            pdf.setFont("Helvetica", 7.5)

            for line in instruction_lines:
                pdf.drawString(text_x, text_y, line)
                text_y -= 9

            text_y -= 2

            pdf.setFillColor(cls.MUTED)

            for line in guide_lines:
                pdf.drawString(text_x, text_y, line)
                text_y -= 9

            column_y[column] = card_bottom - 4 * mm

        # Apresiasi
        lowest_y = min(column_y)

        if lowest_y < 22 * mm:
            raise ValueError(
                "Panduan setiap misi terlalu panjang. "
                "Ringkas isi panduan agar dapat dicetak dalam "
                "satu halaman."
            )

        pdf.setFillColor(cls.LIGHT_BLUE)
        pdf.roundRect(
            margin,
            10 * mm,
            width - 2 * margin,
            10 * mm,
            2 * mm,
            fill=1,
            stroke=0,
        )

        pdf.setFillColor(cls.NAVY)
        pdf.setFont("Helvetica-Bold", 8)
        pdf.drawCentredString(
            width / 2,
            13.5 * mm,
            "Berikan apresiasi atas usaha anak, bukan hanya hasil akhirnya.",
        )

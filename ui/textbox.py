# ============================================================
# ui/textbox.py
# Komponen dialog box bergaya visual novel.
# Menampilkan nama speaker di tab atas, teks di box bawah,
# dan efek typewriter (teks muncul satu per satu).
# ============================================================

import pygame


class DialogBox:
    """
    Dialog box bergaya dating sim:
    - Tab nama speaker di pojok kiri atas box
    - Teks muncul dengan efek typewriter
    - Indikator segitiga kecil di pojok kanan bawah saat teks selesai
    """

    # ── Warna ──────────────────────────────────────────────
    COLOR_BOX_BG      = (245, 235, 215, 220)  # Krem transparan (RGBA)
    COLOR_BOX_BORDER  = (180, 140, 90)         # Coklat border
    COLOR_NAME_BG     = (200, 160, 100)        # Tab nama — coklat hangat
    COLOR_NAME_TEXT   = (255, 245, 225)        # Teks nama — putih krem
    COLOR_DIALOG_TEXT = (60, 40, 20)           # Teks dialog — coklat tua
    COLOR_INDICATOR   = (180, 120, 60)         # Segitiga "lanjut"

    # ── Kecepatan typewriter ────────────────────────────────
    # Makin kecil angkanya, makin cepat teks muncul
    TYPEWRITER_DELAY  = 30   # millisecond per karakter

    def __init__(self, x, y, width, height, font_dialog, font_name):
        """
        Parameter:
            x, y          : posisi kiri atas dialog box
            width, height : ukuran box
            font_dialog   : font untuk teks dialog
            font_name     : font untuk nama speaker (biasanya lebih kecil/bold)
        """
        # ── Rect utama box ─────────────────────────────────
        self.rect       = pygame.Rect(x, y, width, height)
        self.font_dialog = font_dialog
        self.font_name   = font_name

        # ── State dialog ───────────────────────────────────
        self.full_text  = ""    # Teks lengkap yang seharusnya tampil
        self.shown_text = ""    # Teks yang sudah "diketik" sejauh ini
        self.speaker    = ""    # Nama speaker untuk tab nama
        self.finished   = False # True jika typewriter sudah selesai

        # ── Typewriter timing ──────────────────────────────
        self._last_char_time = 0  # Timestamp karakter terakhir ditambahkan
        self._char_index     = 0  # Index karakter berikutnya

        # ── Indikator animasi (segitiga bounce) ────────────
        self._indicator_offset = 0   # Offset vertikal untuk animasi
        self._indicator_dir    = 1   # Arah gerak (1 = turun, -1 = naik)

    def set_dialog(self, text, speaker):
        """
        Set dialog baru. Typewriter akan mulai dari awal.
        Dipanggil setiap kali pindah ke node baru.
        """
        self.full_text   = text
        self.shown_text  = ""
        self.speaker     = speaker
        self.finished    = False
        self._char_index = 0
        self._last_char_time = pygame.time.get_ticks()

    def skip_typewriter(self):
        """
        Langsung tampilkan semua teks (skip animasi typewriter).
        Dipanggil saat player klik sebelum typewriter selesai.
        """
        self.shown_text  = self.full_text
        self._char_index = len(self.full_text)
        self.finished    = True

    def update(self):
        """
        Update state typewriter dan animasi indikator.
        Dipanggil tiap frame di game loop.
        """
        now = pygame.time.get_ticks()

        # ── Typewriter logic ───────────────────────────────
        if not self.finished:
            if now - self._last_char_time >= self.TYPEWRITER_DELAY:
                if self._char_index < len(self.full_text):
                    # Tambahkan satu karakter ke shown_text
                    self.shown_text  += self.full_text[self._char_index]
                    self._char_index += 1
                    self._last_char_time = now
                else:
                    self.finished = True

        # ── Animasi indikator bounce ───────────────────────
        if self.finished:
            self._indicator_offset += 0.15 * self._indicator_dir
            if abs(self._indicator_offset) >= 4:
                self._indicator_dir *= -1  # Balik arah

    def draw(self, screen):
        """
        Gambar dialog box ke screen.
        Urutan layer: box bg → border → nama tab → teks → indikator
        """
        # ── 1. Dialog box background (semi-transparan) ─────
        # Surface terpisah supaya bisa set alpha (transparan)
        box_surface = pygame.Surface(
            (self.rect.width, self.rect.height), pygame.SRCALPHA
        )
        box_surface.fill(self.COLOR_BOX_BG)
        screen.blit(box_surface, (self.rect.x, self.rect.y))

        # ── 2. Border dialog box ───────────────────────────
        pygame.draw.rect(
            screen, self.COLOR_BOX_BORDER,
            self.rect, width=3, border_radius=8
        )

        # ── 3. Tab nama speaker ────────────────────────────
        # Tab berada di ATAS kiri dialog box, sedikit keluar
        if self.speaker:
            name_surf = self.font_name.render(self.speaker, True, self.COLOR_NAME_TEXT)
            name_w    = name_surf.get_width() + 28  # Padding kiri-kanan
            name_h    = 34

            # ── Posisi tab nama ────────────────────────────
            # Geser ke kiri 10px dari sisi kiri box
            # Geser ke atas 17px dari sisi atas box (setengah tinggi tab)
            tab_x = self.rect.x + 10
            tab_y = self.rect.y - 17      # ← ubah angka ini untuk geser tab naik/turun
            tab_rect = pygame.Rect(tab_x, tab_y, name_w, name_h)

            pygame.draw.rect(screen, self.COLOR_NAME_BG, tab_rect, border_radius=6)
            pygame.draw.rect(screen, self.COLOR_BOX_BORDER, tab_rect, width=2, border_radius=6)

            # Teks nama di tengah tab
            screen.blit(name_surf, (tab_x + 14, tab_y + (name_h - name_surf.get_height()) // 2))

        # ── 4. Teks dialog (word wrap manual) ─────────────
        padding_x = 30   # Jarak teks dari sisi kiri-kanan box
        padding_y = 24   # Jarak teks dari sisi atas box
        line_height = self.font_dialog.get_linesize() + 4

        # Pisah teks berdasarkan newline (\n) yang ada di data
        lines = self.shown_text.split("\n")

        for i, line in enumerate(lines):
            text_surf = self.font_dialog.render(line, True, self.COLOR_DIALOG_TEXT)
            text_x    = self.rect.x + padding_x
            text_y    = self.rect.y + padding_y + (i * line_height)
            screen.blit(text_surf, (text_x, text_y))

        # ── 5. Indikator segitiga "lanjut" ─────────────────
        # Muncul hanya saat typewriter selesai
        # Posisinya di pojok kanan bawah dialog box
        if self.finished:
            tri_x = self.rect.right - 24         # ← ubah untuk geser kiri-kanan
            tri_y = self.rect.bottom - 18 + int(self._indicator_offset)  # ← ubah untuk geser atas-bawah
            # Gambar segitiga kecil menghadap bawah
            pygame.draw.polygon(screen, self.COLOR_INDICATOR, [
                (tri_x, tri_y),
                (tri_x + 12, tri_y),
                (tri_x + 6, tri_y + 8),
            ])
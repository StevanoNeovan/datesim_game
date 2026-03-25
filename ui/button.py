# ============================================================
# ui/button.py
# Komponen tombol pilihan di dialog game.
# Dibuat sebagai class supaya bisa di-reuse di semua scene.
# ============================================================

import pygame


class ChoiceButton:
    """
    Tombol pilihan yang muncul saat player harus memilih jalur.
    Punya dua state visual: normal dan highlighted (BFS recommendation).
    """

    # Warna tombol normal
    COLOR_NORMAL_BG     = (245, 235, 220)   # Krem muda
    COLOR_NORMAL_BORDER = (180, 140, 100)   # Coklat medium
    COLOR_NORMAL_TEXT   = (80, 50, 30)      # Coklat tua

    # Warna tombol saat di-hover
    COLOR_HOVER_BG      = (255, 245, 200)   # Krem lebih terang
    COLOR_HOVER_BORDER  = (200, 150, 80)    # Coklat keemasan
    COLOR_HOVER_TEXT    = (60, 30, 10)      # Coklat sangat tua

    # Warna tombol yang direkomendasikan BFS (Rayan's hint)
    COLOR_BFS_BG        = (200, 240, 210)   # Hijau muda
    COLOR_BFS_BORDER    = (80, 160, 100)    # Hijau medium
    COLOR_BFS_TEXT      = (20, 80, 40)      # Hijau tua

    def __init__(self, x, y, width, height, text, font, is_bfs_hint=False):
        """
        Parameter:
            x, y        : posisi kiri atas tombol
            width, height : ukuran tombol
            text        : teks pilihan
            font        : pygame.Font object
            is_bfs_hint : True jika ini rekomendasi BFS (warna beda)
        """
        self.rect       = pygame.Rect(x, y, width, height)
        self.text       = text
        self.font       = font
        self.is_bfs_hint = is_bfs_hint
        self.hovered    = False  # State hover diupdate tiap frame

    def handle_event(self, event):
        """
        Cek apakah tombol diklik.
        Return True jika diklik, False jika tidak.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def update(self, mouse_pos):
        """
        Update state hover berdasarkan posisi mouse.
        Dipanggil tiap frame di game loop.
        """
        self.hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, screen):
        """
        Gambar tombol ke screen.
        Urutan: background → border → teks
        """
        # Pilih warna berdasarkan state
        if self.is_bfs_hint:
            bg     = self.COLOR_BFS_BG
            border = self.COLOR_BFS_BORDER
            text_c = self.COLOR_BFS_TEXT
        elif self.hovered:
            bg     = self.COLOR_HOVER_BG
            border = self.COLOR_HOVER_BORDER
            text_c = self.COLOR_HOVER_TEXT
        else:
            bg     = self.COLOR_NORMAL_BG
            border = self.COLOR_NORMAL_BORDER
            text_c = self.COLOR_NORMAL_TEXT

        # Gambar background tombol
        pygame.draw.rect(screen, bg, self.rect, border_radius=6)

        # Gambar border tombol
        pygame.draw.rect(screen, border, self.rect, width=2, border_radius=6)

        # Kalau ini rekomendasi BFS, tambahkan label kecil di kiri
        if self.is_bfs_hint:
            label_font = pygame.font.SysFont("consolas", 11)
            label_surf = label_font.render("[ RAYAN'S HINT ]", True, (80, 160, 100))
            screen.blit(label_surf, (self.rect.x + 10, self.rect.y + 4))
            text_y = self.rect.centery + 6  # Teks utama sedikit ke bawah
        else:
            text_y = self.rect.centery

        # Render teks pilihan
        text_surf = self.font.render(self.text, True, text_c)
        text_rect = text_surf.get_rect(midleft=(self.rect.x + 16, text_y))
        screen.blit(text_surf, text_rect)
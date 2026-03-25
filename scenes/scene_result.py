# ============================================================
# scenes/scene_result.py
# Scene yang muncul saat game berakhir (menang atau kalah).
# Menampilkan jalur yang ditempuh, perbandingan dengan BFS optimal,
# dan tombol untuk main lagi.
# ============================================================

import pygame
from data.graph import GRAPH


# Jalur BFS optimal (hardcoded untuk referensi)
BFS_OPTIMAL_PATH = [
    "Kenalan",
    "Nanya Tugas",
    "Belajar Bersama di CoffeeShop",
    "Deeptalk",
    "Jadian"
]


class SceneResult:
    """
    Scene akhir game.
    Menampilkan: status menang/kalah, jalur player, jalur BFS optimal,
    dan tombol "Main Lagi".
    """

    # ── Warna ──────────────────────────────────────────────
    COLOR_WIN_BG    = (220, 245, 225)   # Hijau muda
    COLOR_LOSE_BG   = (245, 220, 220)   # Merah muda
    COLOR_WIN_TITLE = (30, 120, 60)     # Hijau tua
    COLOR_LOSE_TITLE= (150, 40, 40)     # Merah tua
    COLOR_TEXT      = (60, 40, 20)      # Coklat tua
    COLOR_BFS_TEXT  = (30, 100, 60)     # Hijau BFS
    COLOR_BTN_BG    = (200, 160, 100)
    COLOR_BTN_TEXT  = (255, 245, 225)
    COLOR_BTN_HOVER = (220, 180, 120)

    def __init__(self, manager, screen_width, screen_height, is_win, player_path, steps):
        self.manager      = manager
        self.W            = screen_width
        self.H            = screen_height
        self.is_win       = is_win
        self.player_path  = player_path
        self.steps        = steps

        self.font_title   = pygame.font.SysFont("consolas", 48, bold=True)
        self.font_body    = pygame.font.SysFont("consolas", 18)
        self.font_small   = pygame.font.SysFont("consolas", 14)
        self.font_btn     = pygame.font.SysFont("consolas", 20, bold=True)

        # Cek apakah player mengikuti jalur BFS optimal
        self.is_perfect   = (player_path == BFS_OPTIMAL_PATH)

        # ── Tombol Main Lagi ────────────────────────────────
        btn_w, btn_h = 260, 52
        # ← posisi tombol: tengah horizontal, 80px dari bawah layar
        self.btn_rect = pygame.Rect(
            self.W // 2 - btn_w // 2,
            self.H - 100,              # ← ubah angka ini untuk geser tombol
            btn_w, btn_h
        )
        self.btn_hovered = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_rect.collidepoint(event.pos):
                self._restart()

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                self._restart()

    def _restart(self):
        """Mulai ulang game dari awal."""
        from scenes.scene_dialog import SceneDialog
        self.manager.set_scene(SceneDialog(self.manager, self.W, self.H))

    def update(self):
        self.btn_hovered = self.btn_rect.collidepoint(pygame.mouse.get_pos())

    def draw(self, screen):
        # ── 1. Background ──────────────────────────────────
        bg_color = self.COLOR_WIN_BG if self.is_win else self.COLOR_LOSE_BG
        screen.fill(bg_color)

        # ── 2. Judul (JADIAN! / GAME OVER) ─────────────────
        title_text  = "JADIAN!" if self.is_win else "GAME OVER"
        title_color = self.COLOR_WIN_TITLE if self.is_win else self.COLOR_LOSE_TITLE
        title_surf  = self.font_title.render(title_text, True, title_color)
        # Posisi: tengah horizontal, 80px dari atas layar
        title_x = self.W // 2 - title_surf.get_width() // 2
        title_y = 80     # ← ubah untuk geser judul
        screen.blit(title_surf, (title_x, title_y))

        # ── 3. Pesan kontekstual ────────────────────────────
        if self.is_win:
            msg = "Selamat! Kamu berhasil menempuh jalur PDKT." \
                  if not self.is_perfect \
                  else "PERFECT! Kamu mengikuti jalur BFS optimal!"
        else:
            msg = "Jalur ini buntu. Tapi setidaknya kamu sudah mencoba."
        msg_surf = self.font_body.render(msg, True, self.COLOR_TEXT)
        screen.blit(msg_surf, (self.W // 2 - msg_surf.get_width() // 2, title_y + 70))

        # ── 4. Tabel perbandingan jalur ─────────────────────
        table_x = self.W // 2 - 400    # ← geser tabel kiri-kanan
        table_y = title_y + 130        # ← geser tabel atas-bawah

        # Label jalur player
        label1 = self.font_body.render(f"Jalurmu ({self.steps} langkah):", True, self.COLOR_TEXT)
        screen.blit(label1, (table_x, table_y))

        player_path_str = " → ".join(self.player_path)
        path1_surf = self.font_small.render(player_path_str, True, self.COLOR_TEXT)
        screen.blit(path1_surf, (table_x, table_y + 28))

        # Label jalur BFS optimal
        label2 = self.font_body.render(
            f"BFS Optimal ({len(BFS_OPTIMAL_PATH)-1} langkah):", True, self.COLOR_BFS_TEXT
        )
        screen.blit(label2, (table_x, table_y + 70))

        bfs_path_str = " → ".join(BFS_OPTIMAL_PATH)
        path2_surf = self.font_small.render(bfs_path_str, True, self.COLOR_BFS_TEXT)
        screen.blit(path2_surf, (table_x, table_y + 98))

        # ── 5. Penjelasan BFS ───────────────────────────────
        explain = (
            "BFS menjelajahi semua kemungkinan level per level, "
            "sehingga jalur yang ditemukan pertama selalu yang terpendek."
        )
        exp_surf = self.font_small.render(explain, True, (100, 80, 60))
        screen.blit(exp_surf, (self.W // 2 - exp_surf.get_width() // 2, table_y + 150))

        # ── 6. Tombol Main Lagi ─────────────────────────────
        btn_color = self.COLOR_BTN_HOVER if self.btn_hovered else self.COLOR_BTN_BG
        pygame.draw.rect(screen, btn_color, self.btn_rect, border_radius=8)
        pygame.draw.rect(screen, (140, 100, 60), self.btn_rect, width=2, border_radius=8)
        btn_surf = self.font_btn.render("[ MAIN LAGI ]", True, self.COLOR_BTN_TEXT)
        screen.blit(btn_surf, (
            self.btn_rect.centerx - btn_surf.get_width() // 2,
            self.btn_rect.centery - btn_surf.get_height() // 2,
        ))
# ============================================================
# scenes/scene_menu.py
# Main menu game PDKT Quest.
# Tampil sebelum game mulai, punya animasi dan tombol:
#   - MULAI GAME
#   - TENTANG
#   - KELUAR
#
# CARA GANTI BACKGROUND MENU:
#   Simpan file ke assets/backgrounds/bg_menu.png (1280x720)
#   Kalau tidak ada, pakai gradient placeholder otomatis.
#
# CARA GANTI LOGO/JUDUL:
#   Simpan file ke assets/ui/logo.png
#   Kalau tidak ada, teks judul tampil otomatis.
# ============================================================

import pygame
import math
import os


# ── Warna tema menu ────────────────────────────────────────
# Palette: hangat, cozy, sedikit vintage — sesuai vibe dating sim
COLOR_BG_TOP       = (30,  20,  50)    # ungu tua (gradient atas)
COLOR_BG_BOTTOM    = (80,  30,  60)    # magenta tua (gradient bawah)
COLOR_TITLE        = (255, 230, 180)   # krem keemasan
COLOR_TITLE_SHADOW = (120, 50,  80)    # shadow judul
COLOR_SUBTITLE     = (220, 170, 140)   # subtitle lebih lembut
COLOR_BTN_BG       = (245, 235, 215)   # krem muda
COLOR_BTN_BORDER   = (180, 130, 90)    # coklat border
COLOR_BTN_TEXT     = (70,  40,  20)    # coklat tua
COLOR_BTN_HOVER_BG = (255, 245, 200)   # krem terang saat hover
COLOR_BTN_HOVER_BD = (210, 150, 80)    # border keemasan saat hover
COLOR_STAR         = (255, 240, 180)   # bintang
COLOR_HEART        = (220, 80,  100)   # hati merah muda
COLOR_PARTICLE     = (255, 200, 160)   # partikel

# ── Ukuran tombol ──────────────────────────────────────────
BTN_W = 320
BTN_H = 54
BTN_GAP = 16     # jarak antar tombol

# Folder assets
BASE_DIR = os.path.join(os.path.dirname(__file__), "..")
BG_PATH  = os.path.join(BASE_DIR, "assets", "backgrounds", "bg_menu.png")
LOGO_PATH= os.path.join(BASE_DIR, "assets", "ui", "logo.png")


class Particle:
    """Partikel hati/bintang yang melayang naik di background."""
    def __init__(self, W, H):
        import random
        self.W = W
        self.H = H
        self.reset(random.randint(0, W), random.randint(0, H))

    def reset(self, x=None, y=None):
        import random
        self.x    = x if x is not None else random.randint(0, self.W)
        self.y    = y if y is not None else self.H + 10
        self.size = random.randint(4, 10)
        self.speed= random.uniform(0.4, 1.2)
        self.alpha= random.randint(100, 220)
        self.wobble_offset = random.uniform(0, math.pi * 2)
        # Tipe: 0 = hati, 1 = bintang
        self.kind = random.randint(0, 1)

    def update(self):
        self.y -= self.speed
        self.x += math.sin(self.y * 0.03 + self.wobble_offset) * 0.5
        if self.y < -20:
            self.reset()

    def draw(self, screen):
        surf = pygame.Surface((self.size * 3, self.size * 3), pygame.SRCALPHA)
        if self.kind == 0:
            # Hati sederhana dari 2 lingkaran + segitiga
            r = self.size // 2
            c = COLOR_HEART + (self.alpha,)
            cx, cy = self.size, self.size + 2
            pygame.draw.circle(surf, c, (cx - r, cy), r)
            pygame.draw.circle(surf, c, (cx + r, cy), r)
            pygame.draw.polygon(surf, c, [
                (cx - self.size, cy + 2),
                (cx + self.size, cy + 2),
                (cx, cy + self.size + 2),
            ])
        else:
            # Bintang 4 titik
            c = COLOR_STAR + (self.alpha,)
            cx, cy = self.size, self.size
            s = self.size
            pygame.draw.polygon(surf, c, [
                (cx, cy - s), (cx + s//3, cy - s//3),
                (cx + s, cy), (cx + s//3, cy + s//3),
                (cx, cy + s), (cx - s//3, cy + s//3),
                (cx - s, cy), (cx - s//3, cy - s//3),
            ])
        screen.blit(surf, (int(self.x) - self.size, int(self.y) - self.size))


class MenuButton:
    """Tombol menu dengan efek hover pixel-art style."""

    def __init__(self, x, y, w, h, text, font):
        self.rect    = pygame.Rect(x, y, w, h)
        self.text    = text
        self.font    = font
        self.hovered = False
        # Offset animasi hover (naik turun)
        self._anim   = 0.0

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        if self.hovered:
            self._anim = min(self._anim + 0.3, math.pi)
        else:
            self._anim = 0.0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, screen):
        # Offset vertikal saat hover (bounce kecil)
        y_off = int(math.sin(self._anim) * -4) if self.hovered else 0
        rect  = self.rect.move(0, y_off)

        bg     = COLOR_BTN_HOVER_BG if self.hovered else COLOR_BTN_BG
        border = COLOR_BTN_HOVER_BD if self.hovered else COLOR_BTN_BORDER

        # Shadow
        shadow_rect = rect.move(3, 4)
        pygame.draw.rect(screen, (40, 20, 30, 120), shadow_rect, border_radius=6)

        # Background
        pygame.draw.rect(screen, bg, rect, border_radius=6)
        # Border
        pygame.draw.rect(screen, border, rect, width=2, border_radius=6)

        # Dekorasi pixel di kiri-kanan saat hover
        if self.hovered:
            px_color = COLOR_BTN_HOVER_BD
            # Pixel kiri
            pygame.draw.rect(screen, px_color, (rect.x - 10, rect.centery - 4, 6, 8))
            pygame.draw.rect(screen, px_color, (rect.x - 16, rect.centery - 2, 4, 4))
            # Pixel kanan
            pygame.draw.rect(screen, px_color, (rect.right + 4, rect.centery - 4, 6, 8))
            pygame.draw.rect(screen, px_color, (rect.right + 12, rect.centery - 2, 4, 4))

        # Teks
        text_surf = self.font.render(self.text, True, COLOR_BTN_TEXT)
        text_rect = text_surf.get_rect(center=rect.center)
        screen.blit(text_surf, text_rect)


class SceneMenu:
    """
    Main menu screen.
    Transisi ke SceneDialog saat player klik MULAI GAME.
    """

    def __init__(self, manager, screen_width, screen_height):
        self.manager = manager
        self.W       = screen_width
        self.H       = screen_height
        self._t      = 0.0   # timer untuk animasi

        # ── Font ────────────────────────────────────────────
        # Ganti path ke font pixel art custom kalau ada
        # Contoh: pygame.font.Font("assets/fonts/pixel.ttf", 48)
        self.font_title    = pygame.font.SysFont("consolas", 52, bold=True)
        self.font_subtitle = pygame.font.SysFont("consolas", 18)
        self.font_btn      = pygame.font.SysFont("consolas", 20, bold=True)
        self.font_small    = pygame.font.SysFont("consolas", 13)

        # ── Background ──────────────────────────────────────
        self._bg = None
        if os.path.exists(BG_PATH):
            try:
                img = pygame.image.load(BG_PATH).convert()
                self._bg = pygame.transform.scale(img, (self.W, self.H))
                print("[Menu] BG loaded")
            except pygame.error as e:
                print(f"[Menu] BG FAIL: {e}")

        # ── Logo ────────────────────────────────────────────
        self._logo = None
        if os.path.exists(LOGO_PATH):
            try:
                self._logo = pygame.image.load(LOGO_PATH).convert_alpha()
                print("[Menu] Logo loaded")
            except pygame.error:
                pass

        # ── Gradient surface (fallback bg) ──────────────────
        self._gradient = self._make_gradient()

        # ── Partikel ────────────────────────────────────────
        self._particles = [Particle(self.W, self.H) for _ in range(35)]

        # ── Tombol ──────────────────────────────────────────
        # Posisi tombol: tengah horizontal, 55% dari atas
        # Ubah center_y untuk geser kelompok tombol naik/turun
        center_x = self.W // 2
        center_y = int(self.H * 0.60)   # <- ubah ini

        self._buttons = [
            MenuButton(
                center_x - BTN_W // 2,
                center_y + i * (BTN_H + BTN_GAP),
                BTN_W, BTN_H,
                label,
                self.font_btn
            )
            for i, label in enumerate(["MULAI GAME", "TENTANG", "KELUAR"])
        ]

        # ── State ────────────────────────────────────────────
        self._show_about = False   # tampilkan panel tentang atau tidak
        self._fade_alpha = 255     # fade in saat pertama buka
        self._fade_in    = True

    def _make_gradient(self):
        """Buat gradient vertikal dari COLOR_BG_TOP ke COLOR_BG_BOTTOM."""
        surf = pygame.Surface((self.W, self.H))
        for y in range(self.H):
            t   = y / self.H
            r   = int(COLOR_BG_TOP[0] + (COLOR_BG_BOTTOM[0] - COLOR_BG_TOP[0]) * t)
            g   = int(COLOR_BG_TOP[1] + (COLOR_BG_BOTTOM[1] - COLOR_BG_TOP[1]) * t)
            b   = int(COLOR_BG_TOP[2] + (COLOR_BG_BOTTOM[2] - COLOR_BG_TOP[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (self.W, y))
        return surf

    # ──────────────────────────────────────────────────────
    # EVENT
    # ──────────────────────────────────────────────────────
    def handle_event(self, event):
        # Tutup panel about dengan klik atau ESC
        if self._show_about:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                self._show_about = False
            return

        for i, btn in enumerate(self._buttons):
            if btn.handle_event(event):
                if i == 0:
                    self._start_game()
                elif i == 1:
                    self._show_about = True
                elif i == 2:
                    pygame.event.post(pygame.event.Event(pygame.QUIT))

    def _start_game(self):
        from audio import AudioManager
        from scenes.scene_dialog import SceneDialog
        # Fade out BGM sebelum pindah scene
        try:
            audio = AudioManager()
            audio.stop_bgm(fade_ms=400)
        except Exception:
            pass
        self.manager.set_scene(SceneDialog(self.manager, self.W, self.H))

    # ──────────────────────────────────────────────────────
    # UPDATE
    # ──────────────────────────────────────────────────────
    def update(self):
        self._t += 0.02

        # Fade in di awal
        if self._fade_in:
            self._fade_alpha = max(0, self._fade_alpha - 6)
            if self._fade_alpha == 0:
                self._fade_in = False

        # Update partikel
        for p in self._particles:
            p.update()

        # Update tombol
        mouse_pos = pygame.mouse.get_pos()
        for btn in self._buttons:
            btn.update(mouse_pos)

    # ──────────────────────────────────────────────────────
    # DRAW
    # ──────────────────────────────────────────────────────
    def draw(self, screen):
        # ── 1. Background ──────────────────────────────────
        if self._bg:
            screen.blit(self._bg, (0, 0))
            # Overlay gelap supaya elemen UI tetap terbaca
            overlay = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 100))
            screen.blit(overlay, (0, 0))
        else:
            screen.blit(self._gradient, (0, 0))

        # ── 2. Partikel ─────────────────────────────────────
        for p in self._particles:
            p.draw(screen)

        # ── 3. Judul / Logo ─────────────────────────────────
        # Judul floating naik turun perlahan
        title_y_off = int(math.sin(self._t * 0.8) * 5)

        if self._logo:
            # Kalau ada logo PNG, gambar itu
            # ── POSISI LOGO ────────────────────────────────
            # Ubah logo_y untuk geser naik/turun
            logo_y = int(self.H * 0.12) + title_y_off   # <- ubah 0.12
            lx = self.W // 2 - self._logo.get_width() // 2
            screen.blit(self._logo, (lx, logo_y))
        else:
            # Teks judul dengan shadow
            title_y = int(self.H * 0.15) + title_y_off  # <- ubah 0.15

            # Shadow
            shadow = self.font_title.render("PDKT QUEST", True, COLOR_TITLE_SHADOW)
            screen.blit(shadow, (self.W // 2 - shadow.get_width() // 2 + 3, title_y + 4))

            # Judul utama
            title = self.font_title.render("PDKT QUEST", True, COLOR_TITLE)
            screen.blit(title, (self.W // 2 - title.get_width() // 2, title_y))

            # Subtitle
            sub = self.font_subtitle.render(
                "— Cari Jalur Terpendek Menuju Hatinya —", True, COLOR_SUBTITLE
            )
            screen.blit(sub, (self.W // 2 - sub.get_width() // 2, title_y + 70))

            # Label kecil BFS
            bfs_label = self.font_small.render(
                "[ Powered by Breadth-First Search ]", True, (180, 140, 120)
            )
            screen.blit(bfs_label, (self.W // 2 - bfs_label.get_width() // 2, title_y + 98))

        # ── 4. Garis dekoratif ──────────────────────────────
        line_y = self._buttons[0].rect.top - 24
        line_alpha = int(180 + math.sin(self._t) * 30)
        line_surf = pygame.Surface((400, 2), pygame.SRCALPHA)
        line_surf.fill((*COLOR_BTN_BORDER, line_alpha))
        screen.blit(line_surf, (self.W // 2 - 200, line_y))

        # ── 5. Tombol ───────────────────────────────────────
        for btn in self._buttons:
            btn.draw(screen)

        # ── 6. Credit kecil di bawah ────────────────────────
        credit = self.font_small.render(
            "D4 Teknik Informatika  —  Universitas Airlangga  —  2026",
            True, (160, 120, 100)
        )
        screen.blit(credit, (self.W // 2 - credit.get_width() // 2, self.H - 28))

        # ── 7. Panel TENTANG ────────────────────────────────
        if self._show_about:
            self._draw_about(screen)

        # ── 8. Fade in overlay ──────────────────────────────
        if self._fade_alpha > 0:
            fade_surf = pygame.Surface((self.W, self.H))
            fade_surf.fill((0, 0, 0))
            fade_surf.set_alpha(self._fade_alpha)
            screen.blit(fade_surf, (0, 0))

    def _draw_about(self, screen):
        """Panel TENTANG — tampil di atas menu saat tombol Tentang diklik."""
        # Overlay gelap
        overlay = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        # Panel
        pw, ph = 700, 420
        px = self.W // 2 - pw // 2
        py = self.H // 2 - ph // 2
        panel = pygame.Rect(px, py, pw, ph)

        bg_surf = pygame.Surface((pw, ph), pygame.SRCALPHA)
        bg_surf.fill((245, 235, 215, 240))
        screen.blit(bg_surf, (px, py))
        pygame.draw.rect(screen, COLOR_BTN_BORDER, panel, width=3, border_radius=10)

        # Judul panel
        font_h  = pygame.font.SysFont("consolas", 22, bold=True)
        font_b  = pygame.font.SysFont("consolas", 15)
        font_s  = pygame.font.SysFont("consolas", 13)

        title_s = font_h.render("TENTANG GAME", True, (70, 40, 20))
        screen.blit(title_s, (self.W // 2 - title_s.get_width() // 2, py + 24))

        # Garis bawah judul
        pygame.draw.line(screen, COLOR_BTN_BORDER,
                         (px + 30, py + 58), (px + pw - 30, py + 58), 1)

        # Isi teks
        lines = [
            ("PDKT QUEST — BFS Edition", True),
            ("", False),
            ("Sebuah visual novel interaktif yang memvisualisasikan", False),
            ("algoritma Breadth-First Search melalui cerita PDKT.", False),
            ("", False),
            ("Cara Main:", True),
            ("Pilih jalur pendekatan Vano ke Davina.", False),
            ("Minta saran Rayan (BFS Advisor) untuk jalur optimal.", False),
            ("Jadian = menemukan jalur terpendek!", False),
            ("", False),
            ("Dibuat oleh Kelompok 01 — D4 Teknik Informatika", False),
            ("Universitas Airlangga — 2026", False),
        ]

        y_cur = py + 72
        for text, bold in lines:
            if not text:
                y_cur += 8
                continue
            f    = font_b if bold else font_s
            col  = (60, 30, 10) if bold else (80, 50, 30)
            surf = f.render(text, True, col)
            screen.blit(surf, (self.W // 2 - surf.get_width() // 2, y_cur))
            y_cur += surf.get_height() + (6 if bold else 3)

        # Hint tutup
        hint = font_s.render("[ Klik atau tekan tombol apapun untuk kembali ]",
                              True, (150, 110, 80))
        screen.blit(hint, (self.W // 2 - hint.get_width() // 2, py + ph - 32))
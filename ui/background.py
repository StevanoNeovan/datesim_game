# ============================================================
# ui/background.py
# Mengurus loading dan penggambaran background tiap scene.
#
# CARA GANTI BACKGROUND:
#   1. Simpan file gambar ke: assets/backgrounds/
#   2. Format: PNG atau JPG, ukuran ideal 1280x720
#   3. Nama file harus sesuai mapping BG_IMAGE_FILES di bawah
#
# CARA TAMBAH LOKASI BARU:
#   1. Tambahkan entry baru di BG_IMAGE_FILES
#   2. Pastikan field "location" di graph.py menggunakan key yang sama
# ============================================================

import pygame
import os


# ── Mapping lokasi → nama file gambar ─────────────────────
# Key harus sama persis dengan field "location" di graph.py
BG_IMAGE_FILES = {
    "kampus"     : "bg_kampus.png",      # ← ganti nama file background kampus
    "kamarVano"  : "bg_kamarVano.png",       # ← ganti nama file background kamar
    "kamarDavina": "bg_kamarDavina.png",       # ← ganti nama file background kamar
    "coffeeshop" : "bg_coffeeshop.png",  # ← ganti nama file background coffeeshop
    "taman"      : "bg_taman.png",       # ← ganti nama file background taman
}

# Warna placeholder per lokasi (dipakai saat file belum ada)
BG_PLACEHOLDER_COLORS = {
    "kampus"     : (180, 200, 230),   # Biru muda
    "kamar"      : (200, 180, 160),   # Coklat muda
    "coffeeshop" : (180, 150, 120),   # Coklat kopi
    "taman"      : (150, 200, 150),   # Hijau muda
}

BG_FOLDER = os.path.join(os.path.dirname(__file__), "..", "assets", "backgrounds")


class BackgroundRenderer:
    """
    Load dan tampilkan background sesuai lokasi node yang aktif.
    Otomatis resize ke ukuran layar.
    """

    def __init__(self, screen_width, screen_height):
        self.screen_width  = screen_width
        self.screen_height = screen_height
        self.images        = {}          # Cache gambar
        self.current_location = None    # Lokasi yang sedang ditampilkan
        self._load_images()

    def _load_images(self):
        for location, filename in BG_IMAGE_FILES.items():
            path = os.path.join(BG_FOLDER, filename)
            if os.path.exists(path):
                try:
                    img = pygame.image.load(path).convert()
                    # Scale ke ukuran layar
                    img = pygame.transform.scale(img, (self.screen_width, self.screen_height))
                    self.images[location] = img
                    print(f"[BackgroundRenderer] Loaded: {filename}")
                except pygame.error as e:
                    print(f"[BackgroundRenderer] Gagal load {filename}: {e}")
                    self.images[location] = None
            else:
                print(f"[BackgroundRenderer] {filename} belum ada, pakai placeholder.")
                self.images[location] = None

    def set_location(self, location):
        """Set lokasi yang akan ditampilkan. Dipanggil saat pindah node."""
        self.current_location = location

    def draw(self, screen):
        """
        Gambar background ke screen.
        Kalau gambar belum ada, gambar placeholder warna solid + label.
        """
        loc = self.current_location
        img = self.images.get(loc) if loc else None

        if img is not None:
            # ── Gambar background asli ──────────────────────
            # Posisi (0, 0) = pojok kiri atas layar
            screen.blit(img, (0, 0))
        else:
            # ── Placeholder warna solid ─────────────────────
            color = BG_PLACEHOLDER_COLORS.get(loc, (100, 100, 120))
            screen.fill(color)

            # Label lokasi di pojok kiri atas
            font  = pygame.font.SysFont("consolas", 16)
            label = font.render(f"[BG: {loc}]", True, (255, 255, 255))
            screen.blit(label, (16, 16))
# ============================================================
# ui/character.py
# Mendukung dua karakter sekaligus di layar.
# Yang sedang berbicara = aktif (terang, besar, naik sedikit).
# Yang diam = tidak aktif (gelap, kecil, turun sedikit).
# ============================================================

import pygame
import os

CHAR_EXPRESSIONS = {
    "Vano": {
        "neutral"           : "vano/vano_neutral.png",
        "happy"             : "vano/vano_happy.png",
        "sad"               : "vano/vano_sad.png",
        "serious"           : "vano/vano_serious.png",
        "confused"          : "vano/vano_confused.png",
        "surprised"         : "vano/vano_surprised.png",
        "call"              : "vano/vano_call.png",
        "holdingphone"      : "vano/vano_holdingPhone.png",
        "purpose"           : "vano/vano_purpose.png",
        "neutral_left"      : "vano/vano_neutral_left.png",
        "happy_left"        : "vano/vano_happy_left.png",
        "sad_right"         : "vano/vano_sad_right.png",
        "serious_left"      : "vano/vano_serious_left.png",
        "confused_right"    : "vano/vano_confused_right.png",
        "surprised_right"   : "vano/vano_surprised_right.png",
        "call_right"        : "vano/vano_call_right.png",
        "holdingphone_right": "vano/vano_holdingPhone_Right.png",
        "holdingphone_happy": "vano/vano_holdingPhone_Happy.png"
    },
    "Davina": {
        "neutral"   : "davina/davina_neutral.png",
        "happy"     : "davina/davina_happy.png",
        "shy"       : "davina/davina_shy.png",
        "excited"   : "davina/davina_excited.png",
        "aversion"  : "davina/davina_aversion.png",
        "dejection" : "davina/davina_dejection.png",
        "holdingp"  : "davina/davina_holdingp.png",
        "holdingp_happy": "davina/davina_holdingp_happy.png",
    },
    "Rayan": {
        "neutral"   : "rayan/rayan_neutral.png",
        "happy"     : "rayan/rayan_happy.png",
        "sad"       : "rayan/rayan_sad.png",
        "serious"   : "rayan/rayan_serious.png",
        "call"      : "rayan/rayan_call.png",
    },
}

DEFAULT_EXPRESSION = "neutral"

PLACEHOLDER_COLORS = {
    "Vano"   : (100, 140, 200),
    "Davina" : (200, 120, 160),
    "Rayan"  : (100, 190, 130),
}

# ── Posisi & ukuran tiap karakter ─────────────────────────
# "side"   : "left" = karakter di kiri layar, menghadap kanan (normal)
#             "right" = karakter di kanan layar, gambar di-FLIP otomatis
# "anchor" : posisi tengah karakter, dalam persen lebar layar (0.0–1.0)
#             contoh: 0.20 = 20% dari kiri, 0.75 = 75% dari kiri (kanan layar)
#
# ATURAN SUPAYA TIDAK NUMPUK:
#   - Karakter kiri  : anchor 0.15 – 0.35
#   - Karakter kanan : anchor 0.65 – 0.85
#   - Jaga jarak minimal ~0.40 antar karakter
CHAR_CONFIG = {
    # Rayan selalu di kiri, menghadap ke kanan (normal, tidak di-flip)
    "Rayan"  : {"side": "left",  "anchor": 0.20},

    # Vano di kanan, gambar di-flip otomatis supaya menghadap ke kiri
    # Pakai ekspresi versi "_right" di graph.py untuk Vano di posisi ini
    # (misal: "confused_right", "neutral_left" menghadap ke Rayan/Davina)
    "Vano"   : {"side": "right", "anchor": 0.78},

    # Davina di kanan juga, tapi anchor sedikit lebih ke tengah
    # supaya keliatan lebih dekat saat dialog dengan Vano
    "Davina" : {"side": "right", "anchor": 0.72},
}

# ── Konstanta visual aktif/tidak aktif ────────────────────
ACTIVE_SCALE      = 1.00    # ukuran karakter aktif (100%)
INACTIVE_SCALE    = 0.88    # ukuran karakter tidak aktif (88%)
INACTIVE_DIM      = 90      # alpha overlay gelap (0=transparan, 255=hitam pekat)
ACTIVE_Y_OFFSET   = 0       # karakter aktif: offset Y dari baseline (px)
INACTIVE_Y_OFFSET = 28      # karakter tidak aktif: turun sekian px

CHAR_FOLDER = os.path.join(os.path.dirname(__file__), "..", "assets", "characters")


class CharacterRenderer:

    def __init__(self):
        self.images = {}
        # Simpan state karakter yang sedang tampil:
        # { "Rayan": {"expr": "happy"}, "Davina": {"expr": "neutral"} }
        self.on_screen = {}
        self._load_all()

    def _load_all(self):
        for char, expressions in CHAR_EXPRESSIONS.items():
            self.images[char] = {}
            for expr, filepath in expressions.items():
                full_path = os.path.join(CHAR_FOLDER, filepath)
                if os.path.exists(full_path):
                    try:
                        img = self._load_transparent(full_path)
                        self.images[char][expr] = img
                        print(f"[Char] OK   {char}/{expr}")
                    except Exception as e:
                        print(f"[Char] FAIL {filepath}: {e}")
                        self.images[char][expr] = None
                else:
                    print(f"[Char] MISS {filepath}")
                    self.images[char][expr] = None

    def _load_transparent(self, full_path):
        """
        Load PNG dengan benar, pastikan alpha channel terjaga.

        KENAPA BISA MUNCUL KOTAK:
        Ada 3 penyebab umum:
        1. File PNG masih mode RGB (belum RGBA) — background belum dihapus
           → Solusi: jalankan remove_bg.py dulu
        2. File sudah RGBA tapi pygame load-nya salah
           → Solusi: convert_alpha() sudah benar
        3. File RGBA tapi Pillow konversinya belum jalan
           → Solusi: pip install pillow

        CARA CEK mode file:
            python -c "from PIL import Image; img=Image.open('file.png'); print(img.mode)"
            Harus RGBA, bukan RGB.
        """
        raw = pygame.image.load(full_path)

        # Cek alpha channel: get_masks()[3] != 0 artinya ada alpha
        if raw.get_masks()[3] != 0:
            # Sudah ada alpha — langsung convert_alpha() untuk performa
            return raw.convert_alpha()

        # Tidak ada alpha → konversi via Pillow
        # Pillow bisa baca PNG mode apa pun dan output RGBA yang benar
        try:
            from PIL import Image
            pil_img = Image.open(full_path).convert("RGBA")
            data    = pil_img.tobytes()
            surface = pygame.image.fromstring(data, pil_img.size, "RGBA").convert_alpha()
            print(f"[Char] INFO converted via Pillow (mode was RGB): {os.path.basename(full_path)}")
            return surface
        except ImportError:
            # Pillow tidak ada — pakai convert_alpha() biasa
            # Kotak mungkin masih muncul, jalankan: pip install pillow
            print(f"[Char] WARN Pillow tidak ada: {os.path.basename(full_path)}")
            return raw.convert_alpha()

    def set_speaking(self, speaker, expression="neutral", show=None, clear=False):
        """
        Dipanggil tiap kali dialog beat baru tampil.

        Parameter:
            speaker    : siapa yang ngomong ("Vano", "Rayan", "Davina", "...")
            expression : ekspresi speaker
            show       : list of dict — paksa tampilkan karakter tertentu
                         Format: [{"char": "Vano", "expr": "neutral_left"}, ...]
                         Gunakan ini di dialog entry narrator supaya karakter
                         tetap tampil di layar meski tidak sedang ngomong.

        Contoh di graph.py:
            # Narrator tapi Vano tetap tampil
            {"speaker": NARRATOR, "text": "...",
             "show": [{"char": CHAR_VANO, "expr": "neutral_left"}]}

            # Narrator, dua karakter tampil sekaligus
            {"speaker": NARRATOR, "text": "...",
             "show": [
                 {"char": CHAR_RAYAN, "expr": "happy"},
                 {"char": CHAR_VANO,  "expr": "neutral_left"},
             ]}
        """

        # ── Mode CLEAR: hapus semua karakter dari layar ────
        # Dipakai saat pindah lokasi yang karakternya beda
        # Contoh: dari kamar Vano ke kamar Davina
        if clear and show is None:
            self.on_screen = {}

        # ── Mode SHOW: paksa tampilkan karakter tertentu ───
        # Dipakai untuk narrator scene atau transisi
        if show is not None:
            self.on_screen = {}
            for item in show:
                char = item["char"]
                expr = item.get("expr", "neutral")
                # Karakter aktif hanya kalau dia juga yang ngomong
                self.on_screen[char] = {
                    "expr"  : expr,
                    "active": char == speaker
                }
            return

        # ── Mode NARRATOR tanpa show ───────────────────────
        # Semua karakter yang sudah on_screen tetap tampil tapi jadi inactive
        if speaker == "...":
            for char in self.on_screen:
                self.on_screen[char]["active"] = False
            return

        # ── Mode NORMAL: karakter ngomong ──────────────────
        # Kalau karakter belum on_screen, tambahkan
        # Kalau sudah penuh (2 karakter), hapus yang paling lama
        if speaker not in self.on_screen:
            if len(self.on_screen) >= 2:
                oldest = next(iter(self.on_screen))
                del self.on_screen[oldest]

        # Speaker jadi aktif, karakter lain jadi inactive
        self.on_screen[speaker] = {"expr": expression, "active": True}
        for char in self.on_screen:
            if char != speaker:
                self.on_screen[char]["active"] = False

    def draw_all(self, screen, W, H):
        """
        Gambar semua karakter yang sedang on_screen.
        Karakter inactive digambar lebih dulu (di belakang).
        """
        # Pisah aktif dan tidak aktif
        inactive = [(c, d) for c, d in self.on_screen.items() if not d["active"]]
        active   = [(c, d) for c, d in self.on_screen.items() if d["active"]]

        # Gambar inactive dulu (biar di belakang karakter aktif)
        for char, data in inactive:
            self._draw_char(screen, char, data["expr"], False, W, H)
        for char, data in active:
            self._draw_char(screen, char, data["expr"], True, W, H)

    def _draw_char(self, screen, char, expression, is_active, W, H):
        """Gambar satu karakter dengan efek aktif/tidak aktif."""
        char_imgs = self.images.get(char, {})
        img = char_imgs.get(expression) or char_imgs.get(DEFAULT_EXPRESSION)

        if img:
            self._draw_image(screen, char, img, is_active, W, H)
        else:
            self._draw_placeholder(screen, char, is_active, W, H)

    def _draw_image(self, screen, char, img, is_active, W, H):
        # ── Scale berdasarkan aktif/tidak aktif ────────────
        scale    = ACTIVE_SCALE if is_active else INACTIVE_SCALE
        y_offset = ACTIVE_Y_OFFSET if is_active else INACTIVE_Y_OFFSET

        char_height  = int(H * 0.80 * scale)    # <- ubah 0.80 untuk perbesar/perkecil
        scale_factor = char_height / img.get_height()
        char_width   = int(img.get_width() * scale_factor)

        # ── FIX 3: smoothscale + paksa convert_alpha() ─────
        # smoothscale lebih halus dari scale biasa (anti-aliased)
        # convert_alpha() memastikan Surface hasil scale tetap
        # punya alpha channel yang valid sebelum di-blit ke screen.
        # Tanpa ini, transform.scale bisa "drop" alpha channel
        # sehingga area transparan jadi kotak putih/hitam.
        scaled = pygame.transform.smoothscale(img, (char_width, char_height))
        if not (scaled.get_flags() & pygame.SRCALPHA):
            scaled = scaled.convert_alpha()

        # ── Flip horizontal kalau karakter di sisi kanan ───
        cfg = CHAR_CONFIG.get(char, {"side": "left", "anchor": 0.5})
        if cfg["side"] == "right":
            scaled = pygame.transform.flip(scaled, True, False)
            # Re-ensure alpha setelah flip
            if not (scaled.get_flags() & pygame.SRCALPHA):
                scaled = scaled.convert_alpha()

        # ── Posisi ─────────────────────────────────────────
        anchor_x = int(W * cfg["anchor"])
        anchor_y = int(H * 0.85) + y_offset     # <- ubah 0.85 untuk naik/turun baseline

        x = anchor_x - char_width // 2
        y = anchor_y - char_height

        # ── Efek gelap untuk karakter tidak aktif ──────────
        if not is_active:
            # Buat salinan surface dengan alpha dikurangi
            # Ini lebih bersih dari overlay dim karena tidak ada
            # kotak baru yang di-blit di atas karakter
            dimmed = scaled.copy()
            dimmed.set_alpha(255 - INACTIVE_DIM)   # makin besar INACTIVE_DIM = makin transparan
            screen.blit(dimmed, (x, y))
        else:
            screen.blit(scaled, (x, y))

    def _draw_placeholder(self, screen, char, is_active, W, H):
        scale  = ACTIVE_SCALE if is_active else INACTIVE_SCALE
        color  = PLACEHOLDER_COLORS.get(char, (150, 150, 150))
        if not is_active:
            color = tuple(max(0, c - 60) for c in color)  # gelapkan warna placeholder
        ph_w   = int(200 * scale)
        ph_h   = int(380 * scale)
        cfg    = CHAR_CONFIG.get(char, {"side": "left", "anchor": 0.5})
        ax     = int(W * cfg["anchor"])
        ay     = int(H * 0.85) + (INACTIVE_Y_OFFSET if not is_active else 0)
        x, y   = ax - ph_w // 2, ay - ph_h
        pygame.draw.rect(screen, color, (x, y, ph_w, ph_h), border_radius=12)
        font   = pygame.font.SysFont("consolas", 13)
        lbl    = font.render(char, True, (255, 255, 255))
        screen.blit(lbl, (x + ph_w // 2 - lbl.get_width() // 2, y + ph_h // 2))

    # Backward compatibility — dipanggil dari scene_dialog versi lama
    def draw(self, screen, speaker, expression, W, H):
        self.set_speaking(speaker, expression)
        self.draw_all(screen, W, H)
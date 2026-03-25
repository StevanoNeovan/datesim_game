# ============================================================
# audio.py
# Mengurus semua audio game: BGM, SFX, dan Voice Over.
# Satu instance AudioManager dipakai di seluruh game.
#
# CARA PAKAI DI SCENE:
#   from audio import AudioManager
#   audio = AudioManager()          # init sekali di SceneDialog
#   audio.play_bgm("kampus")        # ganti musik
#   audio.play_sfx("notif")         # bunyi efek
#   audio.play_voice("Davina", "iyakan")  # voice over
# ============================================================

import pygame
import os

# ── Mapping BGM: lokasi → nama file ───────────────────────
# Key harus sama dengan field "location" di graph.py
# Format .ogg direkomendasikan — lebih kecil, didukung Pygame
BGM_FILES = {
    "kampus"      : "bgm_kampus.ogg",
    "kamar"       : "bgm_kamarVano.ogg",
    "kamar_davina": "bgm_kamarDavina.ogg",  # pakai BGM yang sama dengan kamar Vano
    "coffeeshop"  : "bgm_coffeeshop.ogg",
    "taman"       : "bgm_taman.ogg",
    "menu"        : "bgm_menu.ogg",
}

# ── Mapping SFX: nama → nama file ─────────────────────────
# Tambah entry baru di sini untuk SFX baru
SFX_FILES = {
    "click"      : "sfx_click.ogg",       # klik tombol pilihan
    "notif"      : "sfx_notif.ogg",       # bunyi notifikasi HP
    "heartbreak" : "sfx_heartbreak.ogg",  # masuk dead end
    "win"        : "sfx_win.ogg",         # jadian!
    "typewriter" : "sfx_typing.ogg",  # suara ketik (opsional, tiap karakter)
}

# ── Folder audio ───────────────────────────────────────────
BASE    = os.path.dirname(__file__)
BGM_DIR   = os.path.join(BASE, "assets", "sounds", "bgm")
SFX_DIR   = os.path.join(BASE, "assets", "sounds", "sfx")
VOICE_DIR = os.path.join(BASE, "assets", "sounds", "voice")

# ── Volume default (0.0 – 1.0) ────────────────────────────
DEFAULT_BGM_VOLUME   = 0.5    # <- ubah untuk volume musik latar
DEFAULT_SFX_VOLUME   = 0.8    # <- ubah untuk volume efek suara
DEFAULT_VOICE_VOLUME = 1.0    # <- ubah untuk volume voice over


class AudioManager:
    """
    Satu class untuk handle semua audio.
    Gunakan satu instance di seluruh game (pass sebagai parameter).

    BGM   : loop otomatis, fade out saat ganti lokasi
    SFX   : one-shot, tidak loop
    Voice : one-shot, dimainkan di channel terpisah dari SFX
    """

    def __init__(self):
        # Init pygame mixer kalau belum
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

        # Cache SFX yang sudah di-load (hindari disk I/O tiap kali bunyi)
        self._sfx_cache = {}

        # Lokasi BGM yang sedang berjalan — cegah restart kalau lokasi sama
        self._current_bgm = None

        # Channel terpisah untuk voice supaya tidak tumpuk dengan SFX
        # Pygame punya 8 channel default, kita pakai:
        #   channel 0 = SFX umum
        #   channel 1 = voice over
        self._voice_channel = pygame.mixer.Channel(1)
        self._sfx_channel   = pygame.mixer.Channel(0)

        # Volume
        self.bgm_volume   = DEFAULT_BGM_VOLUME
        self.sfx_volume   = DEFAULT_SFX_VOLUME
        self.voice_volume = DEFAULT_VOICE_VOLUME

        self._load_sfx()
        print("[Audio] AudioManager initialized")

    # ──────────────────────────────────────────────────────
    # SFX LOADING
    # ──────────────────────────────────────────────────────
    def _load_sfx(self):
        """Pre-load semua SFX ke cache saat init."""
        for name, filename in SFX_FILES.items():
            path = os.path.join(SFX_DIR, filename)
            if os.path.exists(path):
                try:
                    sound = pygame.mixer.Sound(path)
                    sound.set_volume(self.sfx_volume)
                    self._sfx_cache[name] = sound
                    print(f"[Audio] SFX loaded: {name}")
                except pygame.error as e:
                    print(f"[Audio] SFX FAIL {filename}: {e}")
                    self._sfx_cache[name] = None
            else:
                print(f"[Audio] SFX MISS: {filename}")
                self._sfx_cache[name] = None

    # ──────────────────────────────────────────────────────
    # BGM
    # ──────────────────────────────────────────────────────
    def play_bgm(self, location, fade_ms=800):
        """
        Putar BGM sesuai lokasi.
        Kalau lokasi sama dengan yang sedang berjalan, tidak restart.

        Parameter:
            location : string key dari BGM_FILES (sama dengan field "location" di graph.py)
            fade_ms  : durasi fade out BGM lama sebelum BGM baru mulai (ms)
                       <- ubah angka ini untuk transisi lebih cepat/lambat
        """
        filename = BGM_FILES.get(location)
        if not filename:
            # Tidak ada BGM untuk lokasi ini — stop musik
            pygame.mixer.music.fadeout(fade_ms)
            self._current_bgm = None
            return

        # Cegah restart kalau lokasi sama
        if self._current_bgm == location:
            return

        path = os.path.join(BGM_DIR, filename)
        if not os.path.exists(path):
            print(f"[Audio] BGM MISS: {filename}")
            return

        try:
            pygame.mixer.music.fadeout(fade_ms)          # fade out yang lama
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.bgm_volume)
            pygame.mixer.music.play(-1, fade_ms=fade_ms) # -1 = loop selamanya
            self._current_bgm = location
            print(f"[Audio] BGM playing: {filename}")
        except pygame.error as e:
            print(f"[Audio] BGM FAIL {filename}: {e}")

    def stop_bgm(self, fade_ms=500):
        """Stop BGM dengan fade out."""
        pygame.mixer.music.fadeout(fade_ms)
        self._current_bgm = None

    def set_bgm_volume(self, volume):
        """Ubah volume BGM (0.0 – 1.0)."""
        self.bgm_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.bgm_volume)

    # ──────────────────────────────────────────────────────
    # SFX
    # ──────────────────────────────────────────────────────
    def play_sfx(self, name):
        """
        Putar sound effect sekali.

        Parameter:
            name : key dari SFX_FILES
                   "click", "notif", "heartbreak", "win", "typewriter"
        """
        sound = self._sfx_cache.get(name)
        if sound:
            self._sfx_channel.play(sound)
        else:
            # File belum ada — diam saja, tidak crash
            pass

    # ──────────────────────────────────────────────────────
    # VOICE OVER
    # ──────────────────────────────────────────────────────
    def play_voice(self, character, voice_key):
        """
        Putar voice over karakter.
        Dipanggil dari scene_dialog saat _next_dialog() dengan key "voice".

        Parameter:
            character : "Davina", "Rayan", "Vano"
            voice_key : nama file tanpa ekstensi
                        misal "iyakan" → assets/sounds/voice/davina/iyakan.ogg

        CARA TAMBAH VOICE BARU:
            1. Rekam/buat file audio, simpan ke assets/sounds/voice/<char>/
            2. Tambah "voice": "nama_key" di dialog entry di graph.py
            3. Done! Tidak perlu ubah kode ini.
        """
        if not character or character == "...":
            return

        # Folder voice per karakter (lowercase)
        char_folder = character.lower()
        path = os.path.join(VOICE_DIR, char_folder, f"{voice_key}.ogg")

        # Coba juga format .mp3 dan .wav sebagai fallback
        if not os.path.exists(path):
            for ext in (".mp3", ".wav"):
                alt = os.path.join(VOICE_DIR, char_folder, f"{voice_key}{ext}")
                if os.path.exists(alt):
                    path = alt
                    break
            else:
                # File tidak ditemukan — skip tanpa error
                return

        try:
            sound = pygame.mixer.Sound(path)
            sound.set_volume(self.voice_volume)
            self._voice_channel.stop()    # stop voice sebelumnya
            self._voice_channel.play(sound)
        except pygame.error as e:
            print(f"[Audio] Voice FAIL {path}: {e}")

    def stop_voice(self):
        """Stop voice yang sedang berjalan."""
        self._voice_channel.stop()
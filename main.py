# ============================================================
# main.py
# Entry point game PDKT Quest.
# Jalankan file ini untuk memulai game: python main.py
# ============================================================

import pygame
import sys
from scenes.scene_manager import SceneManager
from scenes.scene_menu import SceneMenu


# ── Konfigurasi Layar ──────────────────────────────────────
SCREEN_WIDTH  = 1280   # ← ubah lebar layar di sini
SCREEN_HEIGHT = 720    # ← ubah tinggi layar di sini
FPS           = 60     # ← frame per second
WINDOW_TITLE  = "PDKT Quest — BFS Edition"


def main():
    # ── Init Pygame ────────────────────────────────────────
    pygame.init()
    pygame.display.set_caption(WINDOW_TITLE)

    # ── Buat window ────────────────────────────────────────
    # pygame.RESIZABLE = bisa di-resize user (opsional)
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock  = pygame.time.Clock()

    # ── Init scene manager & scene pertama ─────────────────
    manager = SceneManager()
    manager.set_scene(SceneMenu(manager, SCREEN_WIDTH, SCREEN_HEIGHT))

    # ── Game loop ──────────────────────────────────────────
    running = True
    while running:

        # 1. TANGKAP EVENT
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
                break
            manager.handle_event(event)

        # 2. UPDATE STATE
        manager.update()

        # 3. GAMBAR KE SCREEN
        manager.draw(screen)

        # 4. TAMPILKAN FRAME
        pygame.display.flip()

        # 5. JAGA FPS
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
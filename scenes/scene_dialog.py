# ============================================================
# scenes/scene_dialog.py
# Scene gameplay utama.
# Mendukung:
#   - Multi-dialog per node (list of dict)
#   - Ganti background di tengah dialog ("bg" key)
#   - Ganti ekspresi karakter tiap dialog beat ("expr" key)
# ============================================================

import pygame
from data.graph import GRAPH, GOAL_NODE, CHAR_RAYAN
from bfs import BFSAdvisor
from ui.textbox import DialogBox
from ui.button import ChoiceButton
from ui.character import CharacterRenderer
from ui.background import BackgroundRenderer


class SceneDialog:

    COLOR_OVERLAY     = (0, 0, 0, 80)
    COLOR_HP_FULL     = (220, 80, 100)
    COLOR_HP_EMPTY    = (100, 80, 80)
    COLOR_PATH_TEXT   = (240, 230, 210)
    COLOR_HINT_BTN_BG = (200, 240, 210)
    COLOR_HINT_BTN_BD = (80, 160, 100)

    def __init__(self, manager, screen_width, screen_height):
        self.manager = manager
        self.W       = screen_width
        self.H       = screen_height

        self.bg_renderer   = BackgroundRenderer(self.W, self.H)
        self.char_renderer = CharacterRenderer()
        self.bfs_advisor   = BFSAdvisor(GRAPH)

        # ── Font ───────────────────────────────────────────
        # Ganti SysFont dengan pygame.font.Font("assets/fonts/namafont.ttf", size)
        # untuk font pixel art custom
        self.font_dialog = pygame.font.SysFont("consolas", 20)
        self.font_name   = pygame.font.SysFont("consolas", 18, bold=True)
        self.font_ui     = pygame.font.SysFont("consolas", 14)
        self.font_path   = pygame.font.SysFont("consolas", 12)

        # ── Dialog box ─────────────────────────────────────
        # dialog_x / dialog_y : pojok kiri atas dialog box
        # dialog_width        : lebar box
        # dialog_height       : tinggi box
        dialog_x      = 40
        dialog_y      = 490         # <- geser untuk naik/turun dialog box
        dialog_width  = self.W - 80
        dialog_height = 160
        self.dialog_box = DialogBox(
            dialog_x, dialog_y, dialog_width, dialog_height,
            self.font_dialog, self.font_name
        )

        # ── State game ─────────────────────────────────────
        self.current_node     = "Kenalan"
        self.visited          = set(["Kenalan"])
        self.path             = ["Kenalan"]
        self.steps            = 0
        self.hp               = 3
        self.show_choices     = False
        self.show_rayan       = False
        self.buttons          = []
        self.dialog_queue     = []
        self._pending_end     = False

        # Karakter & ekspresi yang sedang ditampilkan
        # Keduanya diupdate tiap kali _next_dialog() dipanggil
        self._current_speaker = "..."
        self._current_expr    = "neutral"   # <- default ekspresi

        self._load_node("Kenalan")

    # ──────────────────────────────────────────────────────
    # LOAD NODE
    # ──────────────────────────────────────────────────────
    def _load_node(self, node_name):
        node = GRAPH[node_name]
        self.current_node = node_name
        self.show_choices = False
        self.show_rayan   = False

        # Set background awal dari field "location" node
        self.bg_renderer.set_location(node["location"])

        # Normalisasi dialog ke list
        raw = node["dialog"]
        if isinstance(raw, str):
            # Format lama: string biasa
            self.dialog_queue = [{
                "speaker" : node["speaker"],
                "text"    : raw,
                "expr"    : "neutral",
            }]
        else:
            # Format baru: list of dict
            # Pastikan setiap entry punya key "expr" (default "neutral")
            self.dialog_queue = [
                {**entry, "expr": entry.get("expr", "neutral")}
                for entry in raw
            ]

        self._next_dialog()

        self._pending_end = node["is_goal"] or node["is_dead_end"]

    def _next_dialog(self):
        """
        Ambil satu dialog dari depan queue.
        Update: speaker, ekspresi, teks dialog box,
        dan background (kalau entry punya key "bg").
        """
        if self.dialog_queue:
            entry = self.dialog_queue.pop(0)

            # Update speaker & ekspresi karakter
            self._current_speaker = entry["speaker"]
            self._current_expr    = entry.get("expr", "neutral")

            # "show" = list karakter yang dipaksa tampil di beat ini
            # Dipakai saat narrator tapi karakter tertentu harus tetap muncul
            # Contoh di graph.py:
            #   {"speaker": NARRATOR, "text": "...",
            #    "show": [{"char": CHAR_VANO, "expr": "neutral_left"}]}
            show  = entry.get("show", None)
            clear = entry.get("clear", False)  # True = hapus semua karakter lama dulu

            # Beritahu CharacterRenderer siapa yang aktif & ekspresinya
            self.char_renderer.set_speaking(
                self._current_speaker,
                self._current_expr,
                show=show,
                clear=clear
            )

            # Update teks dialog box
            self.dialog_box.set_dialog(entry["text"], entry["speaker"])

            # Ganti background kalau entry punya key "bg"
            if "bg" in entry:
                self.bg_renderer.set_location(entry["bg"])

    # ──────────────────────────────────────────────────────
    # CHOICE BUTTONS
    # ──────────────────────────────────────────────────────
    def _build_choice_buttons(self):
        self.buttons  = []
        neighbors = GRAPH[self.current_node]["neighbors"]
        if not neighbors:
            return

        bfs_rec    = self.bfs_advisor.get_recommendation(self.current_node, self.visited)
        btn_x      = 40
        btn_width  = self.W - 80
        btn_height = 44
        btn_gap    = 10
        rayan_h    = 36
        total_h    = len(neighbors) * (btn_height + btn_gap) - btn_gap
        start_y    = self.dialog_box.rect.top - total_h - rayan_h - btn_gap * 2 - 10

        self._rayan_btn_rect = pygame.Rect(btn_x, start_y, btn_width, rayan_h)
        start_y += rayan_h + btn_gap

        for i, neighbor in enumerate(neighbors):
            is_hint = (neighbor == bfs_rec) and self.show_rayan
            btn = ChoiceButton(
                btn_x,
                start_y + i * (btn_height + btn_gap),
                btn_width, btn_height,
                neighbor, self.font_dialog,
                is_bfs_hint=is_hint
            )
            self.buttons.append(btn)

    # ──────────────────────────────────────────────────────
    # EVENT
    # ──────────────────────────────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self.show_choices:
                if not self.dialog_box.finished:
                    # Skip typewriter
                    self.dialog_box.skip_typewriter()
                else:
                    if self.dialog_queue:
                        # Masih ada dialog berikutnya di queue
                        self._next_dialog()
                    elif self._pending_end:
                        # Queue habis dan ini end node
                        self._go_to_result()
                    else:
                        # Queue habis — munculkan pilihan jalur
                        self.show_choices = True
                        self._build_choice_buttons()
            else:
                # Klik tombol Rayan
                if hasattr(self, '_rayan_btn_rect') and \
                   self._rayan_btn_rect.collidepoint(event.pos):
                    self.show_rayan = not self.show_rayan
                    self._build_choice_buttons()
                    return
                # Klik tombol pilihan jalur
                for btn in self.buttons:
                    if btn.handle_event(event):
                        self._choose(btn.text)
                        return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                if not self.dialog_box.finished:
                    self.dialog_box.skip_typewriter()
                elif self.dialog_queue:
                    self._next_dialog()
                elif not self.show_choices and not self._pending_end:
                    self.show_choices = True
                    self._build_choice_buttons()

    def _choose(self, next_node):
        self.steps += 1
        self.visited.add(next_node)
        self.path.append(next_node)
        if GRAPH[next_node]["is_dead_end"]:
            self.hp = max(0, self.hp - 1)
        self._load_node(next_node)

    def _go_to_result(self):
        from scenes.scene_result import SceneResult
        is_win = GRAPH[self.current_node]["is_goal"]
        self.manager.set_scene(
            SceneResult(self.manager, self.W, self.H, is_win, self.path, self.steps)
        )

    # ──────────────────────────────────────────────────────
    # UPDATE
    # ──────────────────────────────────────────────────────
    def update(self):
        self.dialog_box.update()
        if self.show_choices:
            mouse_pos = pygame.mouse.get_pos()
            for btn in self.buttons:
                btn.update(mouse_pos)

    # ──────────────────────────────────────────────────────
    # DRAW
    # ──────────────────────────────────────────────────────
    def draw(self, screen):
        # 1. Background
        self.bg_renderer.draw(screen)

        # 2. Karakter — aktif/tidak aktif otomatis
        # set_speaking sudah dipanggil di _next_dialog(),
        # draw_all menggambar semua karakter on_screen sekaligus
        self.char_renderer.draw_all(screen, self.W, self.H)

        # 3. Overlay gelap di area dialog
        overlay = pygame.Surface((self.W, 280), pygame.SRCALPHA)
        overlay.fill(self.COLOR_OVERLAY)
        screen.blit(overlay, (0, self.dialog_box.rect.top - 20))

        # 4. Tombol pilihan
        if self.show_choices:
            self._draw_rayan_button(screen)
            for btn in self.buttons:
                btn.draw(screen)
            if self.show_rayan:
                self._draw_rayan_dialog(screen)

        # 5. Dialog box
        self.dialog_box.draw(screen)

        # 6. HUD
        self._draw_hud(screen)

    def _draw_rayan_button(self, screen):
        rect  = self._rayan_btn_rect
        color = (160, 220, 180) if self.show_rayan else self.COLOR_HINT_BTN_BG
        pygame.draw.rect(screen, color, rect, border_radius=6)
        pygame.draw.rect(screen, self.COLOR_HINT_BTN_BD, rect, width=2, border_radius=6)
        label = "[ SEMBUNYIKAN SARAN RAYAN ]" if self.show_rayan \
                else "[ TANYA RAYAN — BFS ADVISOR ]"
        surf  = self.font_ui.render(label, True, (20, 80, 40))
        screen.blit(surf, (rect.x + 14, rect.centery - surf.get_height() // 2))

    def _draw_rayan_dialog(self, screen):
        hint_text  = self.bfs_advisor.get_hint_text(self.current_node, self.visited)
        bubble_x   = 40
        bubble_w   = self.W - 80
        bubble_h   = 90
        bubble_y   = self._rayan_btn_rect.top - bubble_h - 8

        bubble_rect = pygame.Rect(bubble_x, bubble_y, bubble_w, bubble_h)
        bg_surf     = pygame.Surface((bubble_w, bubble_h), pygame.SRCALPHA)
        bg_surf.fill((200, 240, 210, 230))
        screen.blit(bg_surf, (bubble_x, bubble_y))
        pygame.draw.rect(screen, (80, 160, 100), bubble_rect, width=2, border_radius=8)

        name_surf = self.font_name.render("Rayan", True, (20, 100, 50))
        screen.blit(name_surf, (bubble_x + 14, bubble_y + 8))

        for i, line in enumerate(hint_text.split("\n")):
            surf = self.font_dialog.render(line, True, (20, 60, 30))
            screen.blit(surf, (bubble_x + 14, bubble_y + 30 + i * 22))

    def _draw_hud(self, screen):
        # HP — kiri atas
        heart_x, heart_y, heart_size = 20, 16, 20
        for i in range(3):
            color = self.COLOR_HP_FULL if i < self.hp else self.COLOR_HP_EMPTY
            cx = heart_x + i * (heart_size + 6) + heart_size // 2
            cy = heart_y + heart_size // 2
            r  = heart_size // 2
            pygame.draw.circle(screen, color, (cx - r//2, cy - 2), r//2 + 1)
            pygame.draw.circle(screen, color, (cx + r//2, cy - 2), r//2 + 1)
            pygame.draw.polygon(screen, color, [
                (cx - r, cy), (cx + r, cy), (cx, cy + r + 2)
            ])

        # Steps — kanan atas
        step_surf = self.font_ui.render(f"STEP: {self.steps}", True, (240, 230, 210))
        screen.blit(step_surf, (self.W - step_surf.get_width() - 16, 16))

        # Path tracker — bawah kiri
        path_str  = " > ".join([n[:12] + ".." if len(n) > 12 else n for n in self.path])
        path_surf = self.font_path.render(f"PATH: {path_str}", True, self.COLOR_PATH_TEXT)
        screen.blit(path_surf, (10, self.H - path_surf.get_height() - 10))
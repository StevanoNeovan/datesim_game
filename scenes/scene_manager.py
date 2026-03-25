# ============================================================
# scenes/scene_manager.py
# Mengatur perpindahan antar scene (layar) dalam game.
# Scene yang ada: SceneDialog (gameplay), SceneResult (menang/kalah)
# ============================================================


class SceneManager:
    """
    Menyimpan scene aktif dan mem-forward semua event,
    update, dan draw ke scene tersebut.

    Cara pindah scene dari dalam scene:
        self.manager.set_scene(SceneResult(self.manager, ...))
    """

    def __init__(self):
        self.current_scene = None

    def set_scene(self, scene):
        """Ganti scene aktif."""
        self.current_scene = scene

    def handle_event(self, event):
        if self.current_scene:
            self.current_scene.handle_event(event)

    def update(self):
        if self.current_scene:
            self.current_scene.update()

    def draw(self, screen):
        if self.current_scene:
            self.current_scene.draw(screen)
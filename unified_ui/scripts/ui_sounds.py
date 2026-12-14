from importlib.resources import files

import flet as ft
import flet_audio as fta

from . import audio



UI_SOUNDS_LEVEL = 0.5



class UISounds:

    # ---------- Setup ----------

    def __init__(self):
        self.enabled = True
        self.page: ft.Page | None = None

        self.sources: dict[str, bytes] = {}
        self.sounds: dict[str, fta.Audio] = {}
        self.pending: set[str] = set()

        for entry in sorted(files("unified_ui.sounds").iterdir(), key=lambda item: item.name):
            if entry.name.endswith(".wav"):
                self.sources[entry.name[:-len(".wav")]] = entry.read_bytes()

        audio.players.add(self)


    def attach(self, page: ft.Page):
        if self.page is page:
            return
        self.page = page
        self.sounds = {
            name: fta.Audio(src=data, autoplay=False, volume=self.effective_volume(), release_mode=fta.ReleaseMode.STOP)
            for name, data in self.sources.items()
        }
        self.pending = set(self.sounds)
        for name, sound in self.sounds.items():
            sound.on_loaded = lambda e, name=name: self.pending.discard(name)
        page.services.extend(self.sounds.values())


    def is_ready(self) -> bool:
        return not self.pending



    # ---------- Volume ----------

    def effective_volume(self) -> float:
        return UI_SOUNDS_LEVEL * audio.get_master_volume()


    def apply_volume(self):
        if self.page is None:
            return

        async def update_volumes():
            for sound in self.sounds.values():
                sound.volume = self.effective_volume()
            self.page.update()

        self.page.run_task(update_volumes)



    # ---------- Playback ----------

    def play(self, name: str):
        if name not in self.sources:
            raise KeyError(f"No UI sound named '{name}', use one of: {', '.join(self.sources)}")
        if self.enabled and name in self.sounds:
            self.page.run_task(self.sounds[name].play)


    def names(self) -> list[str]:
        return list(self.sources)

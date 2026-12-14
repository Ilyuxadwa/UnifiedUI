from importlib.resources import files

import flet as ft
import flet_audio as fta

from .utils import load_config



UI_SOUNDS_CONFIG = load_config("ui_sounds.json")



class UISounds:

    # ---------- Setup ----------

    def __init__(self):
        self.enabled = True
        self.volume = UI_SOUNDS_CONFIG["volume"]
        self.page: ft.Page | None = None

        self.sources: dict[str, bytes] = {}
        self.sounds: dict[str, fta.Audio] = {}

        for entry in sorted(files("unified_ui.sounds").iterdir(), key=lambda item: item.name):
            if entry.name.endswith(".wav"):
                self.sources[entry.name[:-len(".wav")]] = entry.read_bytes()


    def attach(self, page: ft.Page):
        if self.page is page:
            return
        self.page = page
        self.sounds = {
            name: fta.Audio(src=data, autoplay=False, volume=self.volume, release_mode=fta.ReleaseMode.STOP)
            for name, data in self.sources.items()
        }
        page.services.extend(self.sounds.values())



    # ---------- Playback ----------

    def play(self, name: str):
        if name not in self.sources:
            raise KeyError(f"No UI sound named '{name}', use one of: {', '.join(self.sources)}")
        if self.enabled and name in self.sounds:
            self.page.run_task(self.sounds[name].play)


    def names(self) -> list[str]:
        return list(self.sources)

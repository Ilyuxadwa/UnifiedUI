import asyncio
import os
import time
import weakref

import flet as ft
import flet_audio as fta

from .utils import asset_dir



SOUNDS_DIR = asset_dir("sounds")
SOUND_EXTENSIONS = (".mp3", ".wav", ".ogg", ".m4a", ".aac", ".flac")
LOAD_TIMEOUT = 10
LOAD_POLL_INTERVAL = 0.05



# ---------- Master volume ----------

master_volume = 1.0
players = weakref.WeakSet()


def set_master_volume(value: float):
    global master_volume
    master_volume = max(0.0, min(1.0, float(value)))
    for player in list(players):
        player.apply_volume()


def get_master_volume() -> float:
    return master_volume



# ---------- Loading ----------

def all_ready() -> bool:
    return all(player.is_ready() for player in list(players))


async def wait_until_ready(timeout: float = LOAD_TIMEOUT):
    deadline = time.monotonic() + timeout
    while not all_ready() and time.monotonic() < deadline:
        await asyncio.sleep(LOAD_POLL_INTERVAL)



class AudioController:

    # ---------- Setup ----------

    def __init__(self, page: ft.Page, volume: float = 1.0, muted: bool = False):
        self.page = page
        self.volume = volume
        self.muted = muted

        self.sounds: dict[str, fta.Audio] = {}
        self.levels: dict[str, float | None] = {}
        self.aliases: dict[str, list[str]] = {}
        self.pending: set[str] = set()
        self.ready_callback = None

        players.add(self)
        self.load_folder()


    def load_folder(self):
        if not os.path.isdir(SOUNDS_DIR):
            return

        for root, dirs, files in os.walk(SOUNDS_DIR):
            dirs.sort()
            for file_name in sorted(files):
                stem, extension = os.path.splitext(file_name)
                if extension.lower() not in SOUND_EXTENSIONS:
                    continue
                src = os.path.relpath(os.path.join(root, file_name), SOUNDS_DIR).replace(os.sep, "/")
                name = os.path.splitext(src)[0]
                self.add_sound(name, src)
                if name != stem:
                    self.aliases.setdefault(stem, []).append(name)


    def add_sound(self, name: str, src: str, volume: float | None = None, loop: bool = False):
        old = self.sounds.get(name)
        self.levels[name] = volume
        audio = fta.Audio(
            src=SOUNDS_DIR + "/" + src,
            autoplay=False,
            volume=self.effective_volume(name),
            release_mode=fta.ReleaseMode.LOOP if loop else fta.ReleaseMode.STOP,
        )
        self.sounds[name] = audio
        self.pending.add(name)

        def on_loaded(e):
            self.pending.discard(name)
            if not self.pending and self.ready_callback:
                self.ready_callback()

        audio.on_loaded = on_loaded

        async def mount():
            self.page.services[:] = [service for service in self.page.services if service is not old]
            self.page.services.append(audio)
            self.page.update()

        self.page.run_task(mount)


    def on_ready(self, callback):
        self.ready_callback = callback
        if not self.pending:
            callback()


    def is_ready(self) -> bool:
        return not self.pending



    # ---------- Lookup ----------

    def get_sound(self, name: str) -> fta.Audio:
        audio = self.sounds.get(name)
        if audio is not None:
            return audio

        matches = self.aliases.get(name, [])
        if len(matches) == 1:
            return self.sounds[matches[0]]
        if matches:
            raise KeyError(f"Sound name '{name}' is ambiguous, use one of: {', '.join(matches)}")
        raise KeyError(f"No sound named '{name}' in '{SOUNDS_DIR}'")


    def sound_names(self) -> list[str]:
        return list(self.sounds)



    # ---------- Volume ----------

    def effective_volume(self, name: str) -> float:
        level = self.levels.get(name)
        return (level if level is not None else self.volume) * master_volume


    def apply_volume(self):
        async def update_volumes():
            for name, audio in self.sounds.items():
                audio.volume = self.effective_volume(name)
            self.page.update()

        self.page.run_task(update_volumes)


    def set_volume(self, value: float):
        self.volume = max(0.0, min(1.0, value))
        self.apply_volume()


    def get_volume(self) -> float:
        return self.volume


    def set_muted(self, muted: bool):
        self.muted = muted
        if muted:
            self.stop_all()


    def is_muted(self) -> bool:
        return self.muted



    # ---------- Playback ----------

    def play(self, name: str):
        audio = self.get_sound(name)
        if not self.muted:
            self.page.run_task(audio.play)


    def stop(self, name: str):
        self.page.run_task(self.halt, self.get_sound(name))


    def stop_all(self):
        for audio in self.sounds.values():
            self.page.run_task(self.halt, audio)


    async def halt(self, audio: fta.Audio):
        await audio.pause()
        await audio.seek(0)

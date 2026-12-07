import os
import shutil
import sys



# ---------- User content ----------

USER_DIR = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else "."


def user_path(path: str) -> str:
    return os.path.normpath(os.path.join(USER_DIR, path))


def user_copy(path: str) -> str:
    target = user_path(path)
    if not os.path.exists(target) and os.path.exists(path):
        if os.path.isdir(path):
            shutil.copytree(path, target)
        else:
            os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
            shutil.copy2(path, target)
    return target

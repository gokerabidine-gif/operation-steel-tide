"""Launch the bundled Heaven3D HQ FPS Arena as a standalone Android game."""
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(HERE, "game_project", "main.heaven3d")
LOG = os.path.join(os.path.expanduser("~"), "heaven3d_android_startup.log")


def log(message):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(str(message) + "\n")
    except Exception:
        pass
    try:
        print(str(message), flush=True)
    except Exception:
        pass


def main():
    try:
        if os.path.exists(LOG):
            os.remove(LOG)
        log("Heaven3D Android game boot")
        log("Python: " + sys.version)
        log("Project: " + PROJECT)
        if not os.path.isfile(PROJECT):
            raise FileNotFoundError("Bundled game project is missing: " + PROJECT)

        # Keep the engine and its project packages discoverable from the APK.
        sys.path.insert(0, HERE)
        import Heaven3D as H
        H._h3d_set_splash_mode("off")
        import pygame
        info = pygame.display.Info()
        width = max(960, int(info.current_w or 1280))
        height = max(540, int(info.current_h or 720))
        log("Display: %sx%s" % (width, height))
        log("Starting full HQ FPS Arena runtime")
        game = H.HeavenEngine(
            mode="runtime",
            width=width,
            height=height,
            project_path=PROJECT,
        )
        game.run()
    except BaseException:
        details = traceback.format_exc()
        log("FATAL: " + details)
        raise


if __name__ == "__main__":
    main()

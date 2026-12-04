"""Heaven3D Android startup diagnostics and staged loading screen."""
import os
import sys
import time
import textwrap
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(HERE, "game_project", "main.heaven3d")
LOG = os.path.join(os.path.expanduser("~"), "heaven3d_android_startup.log")
pygame = None
screen = None
font = None
clock = None
stage = "Python bootstrap"


def log(message):
    line = str(message)
    try:
        with open(LOG, "a", encoding="utf-8") as stream:
            stream.write(line + "\n")
            stream.flush()
    except Exception:
        pass
    try:
        print(line, flush=True)
    except Exception:
        pass
    # Android logcat is useful when the process exits before a screen can stay open.
    try:
        from jnius import autoclass
        autoclass("android.util.Log").e("Heaven3DStartup", line)
    except Exception:
        pass


def show_status(message, detail=""):
    """Draw a simple non-OpenGL diagnostic/loading screen and pump Android events."""
    global screen, font, clock
    log("STAGE: " + message + ((" | " + detail) if detail else ""))
    if screen is None or pygame is None:
        return
    try:
        screen.fill((15, 20, 29))
        heading = font.render("HEAVEN3D - STARTUP CHECK", True, (110, 205, 255))
        screen.blit(heading, (24, 28))
        lines = [message, detail, "Please wait..."]
        y = 105
        for line in lines:
            if line:
                wrapped = textwrap.wrap(str(line), width=58) or [""]
                for part in wrapped:
                    rendered = font.render(part, True, (240, 240, 240))
                    screen.blit(rendered, (24, y))
                    y += 34
        pygame.display.flip()
        # Briefly process events so Android does not treat the splash as frozen.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise SystemExit
        clock.tick(15)
    except SystemExit:
        raise
    except BaseException as exc:
        log("Status screen unavailable: " + repr(exc))


def show_failure(details):
    log("STARTUP FAILED AT: " + stage)
    log(details)
    try:
        from jnius import autoclass
        autoclass("android.util.Log").e("Heaven3DStartup", details)
    except Exception:
        pass
    if screen is None:
        return
    try:
        lines = ["STARTUP FAILED", stage, "Error details are saved in heaven3d_android_startup.log", ""]
        lines.extend(str(details).splitlines()[-18:])
        while True:
            screen.fill((35, 12, 16))
            y = 18
            for line in lines:
                for part in (textwrap.wrap(line, width=62) or [""]):
                    screen.blit(font.render(part, True, (255, 225, 225)), (16, y))
                    y += 27
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACK):
                    return
            clock.tick(10)
    except BaseException as exc:
        log("Could not keep failure screen open: " + repr(exc))


def main():
    global pygame, screen, font, clock, stage
    try:
        try:
            if os.path.exists(LOG):
                os.remove(LOG)
        except Exception:
            pass
        log("Heaven3D Android diagnostic boot")
        log("Python: " + sys.version)
        log("Project path: " + PROJECT)

        stage = "Initializing Android display (Pygame/SDL)"
        import pygame as pygame_module
        pygame = pygame_module
        pygame.init()
        info = pygame.display.Info()
        width = max(960, int(info.current_w or 1280))
        height = max(540, int(info.current_h or 720))
        # Keep the startup/diagnostic surface non-OpenGL. HeavenEngine owns
        # the only OpenGL window creation (and ModernGL context creation).
        # Creating an OPENGL surface here and then calling set_mode(OPENGL)
        # again inside HeavenEngine can recreate the Android SDL GL surface
        # and invalidate the context before the renderer has initialized.
        log("Creating temporary SDL diagnostic surface (no GL context)")
        screen = pygame.display.set_mode((width, height))
        log("Temporary diagnostic surface created; engine will create GL surface once")
        pygame.display.set_caption("Heaven3D - Startup check")
        font = pygame.font.Font(None, 28)
        clock = pygame.time.Clock()
        show_status("Starting diagnostic...", "Preparing game files")

        stage = "Checking bundled game files"
        show_status("Checking game files")
        if not os.path.isfile(PROJECT):
            raise FileNotFoundError("Missing bundled project: " + PROJECT)

        stage = "Loading Heaven3D Python engine"
        show_status("Loading Heaven3D engine")
        sys.path.insert(0, HERE)
        import Heaven3D as H
        H._h3d_set_splash_mode("off")

        stage = "Creating OpenGL context and renderer"
        show_status("Creating graphics context", "Checking OpenGL and renderer compatibility")
        game = H.HeavenEngine(
            mode="runtime",
            width=width,
            height=height,
            project_path=PROJECT,
        )

        stage = "Entering game loop"
        show_status("Engine initialized", "Starting game...")
        log("Engine initialized successfully; entering game loop")
        game.run()
    except BaseException:
        details = traceback.format_exc()
        show_failure(details)
        if screen is None:
            raise


if __name__ == "__main__":
    main()

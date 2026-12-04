"""Launch Heaven3D and keep a readable on-device error screen if startup fails."""
import os
import sys
import textwrap
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(HERE, "game_project", "main.heaven3d")
LOG = os.path.join(os.path.expanduser("~"), "heaven3d_android_startup.log")


def log(message):
    line = str(message)
    try:
        with open(LOG, "a", encoding="utf-8") as stream:
            stream.write(line + "\n")
    except Exception:
        pass
    try:
        print(line, flush=True)
    except Exception:
        pass


def show_startup_error(pygame, screen_size, stage, details):
    """Show the real Python/OpenGL startup exception instead of closing."""
    try:
        width, height = screen_size
        screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Heaven3D - Startup diagnostic")
        font_size = max(18, min(30, width // 42))
        font = pygame.font.Font(None, font_size)
        small = pygame.font.Font(None, max(16, font_size - 4))
        lines = [
            "HEAVEN3D COULD NOT START",
            "",
            "Startup stage: " + str(stage),
            "Scroll to read the full error.",
            "",
        ]
        for raw in str(details).splitlines():
            wrapped = textwrap.wrap(raw, width=max(28, width // max(8, font_size // 2)),
                                    replace_whitespace=False, drop_whitespace=False)
            lines.extend(wrapped or [""])
        rendered = [font.render(line, True, (255, 110, 90)) if i == 0
                    else small.render(line, True, (235, 235, 235))
                    for i, line in enumerate(lines)]
        line_height = max(24, font_size + 5)
        scroll = 0
        max_scroll = max(0, len(rendered) * line_height - height + 30)
        clock = pygame.time.Clock()
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_BACK):
                        running = False
                    elif event.key == pygame.K_UP:
                        scroll = max(0, scroll - line_height * 3)
                    elif event.key == pygame.K_DOWN:
                        scroll = min(max_scroll, scroll + line_height * 3)
                elif event.type == pygame.MOUSEWHEEL:
                    scroll = min(max_scroll, max(0, scroll - event.y * line_height * 3))
                elif event.type == getattr(pygame, "FINGERDOWN", -999):
                    scroll = min(max_scroll, scroll + line_height * 4)
            screen.fill((17, 20, 26))
            y = 12 - scroll
            for item in rendered:
                if -line_height < y < height:
                    screen.blit(item, (14, y))
                y += line_height
            pygame.display.flip()
            clock.tick(30)
    except BaseException as display_error:
        log("Could not display diagnostic screen: " + repr(display_error))


def main():
    stage = "Python bootstrap"
    pygame = None
    screen_size = (1280, 720)
    try:
        if os.path.exists(LOG):
            os.remove(LOG)
        log("Heaven3D Android boot diagnostic")
        log("Python: " + sys.version)
        log("Project: " + PROJECT)
        if not os.path.isfile(PROJECT):
            raise FileNotFoundError("Bundled game project is missing: " + PROJECT)

        stage = "Importing Pygame / creating Android display"
        import pygame as pygame_module
        pygame = pygame_module
        pygame.init()
        info = pygame.display.Info()
        width = max(960, int(info.current_w or 1280))
        height = max(540, int(info.current_h or 720))
        screen_size = (width, height)
        pygame.display.set_mode(screen_size)
        pygame.display.set_caption("Heaven3D - Starting")
        pygame.display.flip()
        log("Display ready: %sx%s" % screen_size)

        stage = "Importing Heaven3D engine"
        sys.path.insert(0, HERE)
        import Heaven3D as H
        H._h3d_set_splash_mode("off")

        stage = "Creating OpenGL window/context and renderer"
        log("Creating Heaven3D runtime; renderer/context errors will remain visible")
        game = H.HeavenEngine(
            mode="runtime",
            width=width,
            height=height,
            project_path=PROJECT,
        )

        stage = "Running game loop"
        log("Heaven3D runtime initialized; entering game loop")
        game.run()
    except BaseException:
        details = traceback.format_exc()
        log("FATAL AT STAGE: " + stage)
        log(details)
        if pygame is not None:
            show_startup_error(pygame, screen_size, stage, details)
        else:
            raise


if __name__ == "__main__":
    main()

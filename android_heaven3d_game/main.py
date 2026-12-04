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



def _install_android_gles_compat(engine_module):
    """Request GLES 3.0 and translate the engine's GLSL 330 shaders to GLSL ES 300."""
    import moderngl

    # Android provides OpenGL ES. ModernGL's desktop default requirement (3.3)
    # rejects a valid GLES 3.0 context, so request the GLES 3.0 feature level.
    original_create_context = moderngl.create_context

    def create_android_context(*args, **kwargs):
        kwargs.setdefault("require", 300)
        ctx = original_create_context(*args, **kwargs)
        version = getattr(ctx, "version_code", 0)
        info = getattr(ctx, "info", {})
        log("OpenGL context created; version_code=" + str(version))
        for key in ("GL_VENDOR", "GL_RENDERER", "GL_VERSION", "GLSL_VERSION"):
            try:
                if key in info:
                    log(key + ": " + str(info[key]))
            except Exception:
                pass
        if version < 300:
            raise RuntimeError(
                "Android graphics context is below OpenGL ES 3.0; "
                "Heaven3D requires GLES 3.0 for its renderer."
            )
        return ctx

    moderngl.create_context = create_android_context

    # SDL creates the OpenGL surface inside HeavenEngine. On Android that
    # surface must be an ES context, not a desktop core-profile context.
    real_set_mode = pygame.display.set_mode

    def android_set_mode(*args, **kwargs):
        flags = kwargs.get("flags", args[1] if len(args) > 1 else 0)
        if flags & pygame.OPENGL:
            attributes = (
                ("GL_CONTEXT_PROFILE_MASK", "GL_CONTEXT_PROFILE_ES", 4),
                ("GL_CONTEXT_MAJOR_VERSION", None, 3),
                ("GL_CONTEXT_MINOR_VERSION", None, 0),
                ("GL_DEPTH_SIZE", None, 24),
                ("GL_STENCIL_SIZE", None, 8),
                ("GL_DOUBLEBUFFER", None, 1),
            )
            for attr_name, value_name, value in attributes:
                attr = getattr(pygame, attr_name, None)
                if attr is None:
                    continue
                if value_name:
                    value = getattr(pygame, value_name, value)
                try:
                    pygame.display.gl_set_attribute(attr, value)
                except Exception as exc:
                    log("Could not set " + attr_name + ": " + repr(exc))
        surface = real_set_mode(*args, **kwargs)
        if flags & pygame.OPENGL:
            for attr_name in ("GL_CONTEXT_PROFILE_MASK", "GL_CONTEXT_MAJOR_VERSION", "GL_CONTEXT_MINOR_VERSION"):
                attr = getattr(pygame, attr_name, None)
                if attr is not None:
                    try:
                        log("SDL GL " + attr_name + "=" + str(pygame.display.gl_get_attribute(attr)))
                    except Exception as exc:
                        log("Could not read " + attr_name + ": " + repr(exc))
        return surface

    pygame.display.set_mode = android_set_mode

    # All built-in renderer shaders are GLSL 330 core. GLES 3.0 uses GLSL ES
    # 300; precision defaults are mandatory in fragment shaders.
    converted = 0
    for name, value in list(vars(engine_module).items()):
        if isinstance(value, str) and "#version 330 core" in value:
            engine_module.__dict__[name] = value.replace(
                "#version 330 core",
                "#version 300 es\nprecision highp float;\nprecision highp int;"
            )
            converted += 1
    log("Translated built-in GLSL shaders from 330 core to 300 es: " + str(converted))
    if converted:
        log("Translated module-level GLSL strings: " + str(converted))
    else:
        log("Module-level shader strings were already translated before engine import")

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

        stage = "Preparing Android-compatible shader source"
        show_status("Preparing graphics shaders", "Adapting shader language for Android GLES")
        engine_source_path = os.path.join(HERE, "Heaven3D.py")
        with open(engine_source_path, "r", encoding="utf-8") as source_file:
            engine_source = source_file.read()
        shader_directive = "#version 330 core"
        shader_replacement = (
            "#version 300 es\\n"
            "precision highp float;\\n"
            "precision highp int;"
        )
        shader_count = engine_source.count(shader_directive)
        if shader_count:
            engine_source = engine_source.replace(shader_directive, shader_replacement)
            with open(engine_source_path, "w", encoding="utf-8") as source_file:
                source_file.write(engine_source)
        remaining_desktop_shaders = engine_source.count(shader_directive)
        log("Android shader source conversion: converted=" + str(shader_count)
            + ", remaining desktop directives=" + str(remaining_desktop_shaders))
        if remaining_desktop_shaders:
            raise RuntimeError("Unconverted desktop GLSL directives remain in Heaven3D.py")

        stage = "Loading Heaven3D Python engine"
        show_status("Loading Heaven3D engine")
        sys.path.insert(0, HERE)
        import Heaven3D as H
        _install_android_gles_compat(H)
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

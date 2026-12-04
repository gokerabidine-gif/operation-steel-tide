""""Android OpenGL/ModernGL probe with Android-native startup diagnostics."""
import os
import sys
import time
import traceback
import struct

LOG_PATH = os.path.join(os.path.expanduser("~"), "probe_result.txt")


def log(message):
    line = str(message)
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as stream:
            stream.write(line + "\\n")
    except Exception:
        pass
    print(line, flush=True)
    try:
        sys.stderr.write(line + "\\n")
        sys.stderr.flush()
    except Exception:
        pass


def android_alert(message):
    """Use an Android dialog even when Pygame cannot import or initialize."""
    try:
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        AlertDialogBuilder = autoclass("android.app.AlertDialog$Builder")
        activity = PythonActivity.mActivity
        builder = AlertDialogBuilder(activity)
        builder.setTitle("Heaven3D startup error")
        builder.setMessage(str(message)[-2500:])
        builder.setCancelable(False)
        builder.setPositiveButton("Close", None)
        builder.show()
        return True
    except Exception as dialog_error:
        log("ANDROID_DIALOG_FAILED=" + repr(dialog_error))
        return False


def show_failure(pygame, error_text):
    """Show a readable failure screen if SDL is available."""
    try:
        from pygame.locals import QUIT, KEYDOWN, K_ESCAPE
        try:
            pygame.display.quit()
            pygame.display.init()
            screen = pygame.display.set_mode((960, 540))
        except Exception:
            screen = pygame.display.set_mode((960, 540))
        pygame.display.set_caption("Heaven3D Android diagnostic")
        font = pygame.font.Font(None, 25)
        small = pygame.font.Font(None, 20)
        lines = []
        for raw in error_text.splitlines():
            while len(raw) > 72:
                lines.append(raw[:72])
                raw = raw[72:]
            lines.append(raw)
        clock = pygame.time.Clock()
        while True:
            screen.fill((18, 22, 30))
            y = 15
            for index, line in enumerate(lines[-18:]):
                color = (255, 115, 105) if index == 0 else (225, 230, 238)
                screen.blit(font.render(line, True, color), (14, y))
                y += 27
            screen.blit(small.render("Startup failed. Screenshot this screen.", True, (120, 200, 255)), (14, 510))
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                    return
            clock.tick(10)
    except Exception as display_error:
        log("DIAGNOSTIC_DISPLAY_FAILED=" + repr(display_error))
        android_alert(error_text)


def main():
    pygame = None
    try:
        if os.path.exists(LOG_PATH):
            os.remove(LOG_PATH)
        log("BOOT=python-entry")
        log("PYTHON=" + sys.version)
        log("ANDROID_ARGUMENT=" + str(os.environ.get("ANDROID_ARGUMENT")))
        log("ANDROID_PRIVATE=" + str(os.environ.get("ANDROID_PRIVATE")))
        log("STAGE=import-pygame")
        import pygame
        from pygame.locals import OPENGL, DOUBLEBUF
        pygame.init()
        log("PYGAME_VERSION=" + str(pygame.version.ver))
        log("DISPLAY_DRIVER=" + str(pygame.display.get_driver()))
        log("STAGE=create-opengl-window")
        pygame.display.set_mode((960, 540), OPENGL | DOUBLEBUF)
        log("OPENGL_SURFACE=OK")
        log("STAGE=import-moderngl")
        import moderngl
        log("MODERNGL_VERSION=" + str(moderngl.__version__))
        log("STAGE=create-moderngl-context")
        ctx = moderngl.create_context()
        for key in ("GL_VERSION", "GL_VENDOR", "GL_RENDERER", "GL_SHADING_LANGUAGE_VERSION"):
            log(key + "=" + str(ctx.info.get(key)))
        log("STAGE=compile-glsl-330")
        program = ctx.program(
            vertex_shader="""#version 330 core
                in vec2 in_pos;
                void main() { gl_Position = vec4(in_pos, 0.0, 1.0); }
            """,
            fragment_shader="""#version 330 core
                out vec4 frag;
                void main() { frag = vec4(0.2, 0.7, 1.0, 1.0); }
            """,
        )
        vertices = ctx.buffer(struct.pack("6f", -0.7, -0.6, 0.7, -0.6, 0.0, 0.7))
        vao = ctx.vertex_array(program, [(vertices, "2f", "in_pos")])
        ctx.clear(0.04, 0.06, 0.10)
        vao.render()
        pygame.display.flip()
        log("GLSL_330_COMPILE=PASS")
        log("RESULT=PASS")
        clock = pygame.time.Clock()
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
            clock.tick(30)
    except BaseException:
        error_text = traceback.format_exc()
        log("RESULT=FAIL")
        log(error_text)
        if pygame is not None:
            show_failure(pygame, error_text)
        else:
            android_alert(error_text)
    finally:
        try:
            if pygame is not None:
                pygame.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()

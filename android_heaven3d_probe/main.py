"""Android OpenGL/ModernGL compatibility probe with on-screen diagnostics."""
import os
import sys
import time
import traceback

LOG_PATH = os.path.join(os.path.expanduser("~"), "probe_result.txt")


def log(message):
    line = str(message)
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as stream:
            stream.write(line + "\n")
    except Exception:
        pass
    print(line, flush=True)
    try:
        sys.stderr.write(line + "\n")
        sys.stderr.flush()
    except Exception:
        pass


def show_failure(pygame, error_text):
    """Keep the app open and show the exception instead of exiting silently."""
    try:
        from pygame.locals import QUIT, KEYDOWN, K_ESCAPE
        try:
            screen = pygame.display.get_surface()
            if screen is None or screen.get_flags() & pygame.OPENGL:
                screen = pygame.display.set_mode((960, 540))
        except Exception:
            screen = pygame.display.set_mode((960, 540))
        pygame.display.set_caption("Heaven3D Android diagnostic")
        font = pygame.font.Font(None, 27)
        small = pygame.font.Font(None, 21)
        lines = []
        for raw in error_text.splitlines():
            while len(raw) > 68:
                lines.append(raw[:68])
                raw = raw[68:]
            lines.append(raw)
        screen.fill((18, 22, 30))
        y = 18
        for index, line in enumerate(lines[-17:]):
            color = (255, 115, 105) if index == 0 else (225, 230, 238)
            screen.blit(font.render(line, True, color), (18, y))
            y += 27
        screen.blit(small.render("Startup failed. Screenshot this screen; press Back/Esc to close.", True, (120, 200, 255)), (18, 510))
        pygame.display.flip()
        while True:
            for event in pygame.event.get():
                if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                    return
            pygame.time.wait(100)
    except Exception as display_error:
        log("DIAGNOSTIC_DISPLAY_FAILED=" + repr(display_error))
        # Leave a useful trace in logcat even if SDL cannot show the error.


def main():
    pygame = None
    try:
        if os.path.exists(LOG_PATH):
            os.remove(LOG_PATH)
        log("BOOT=starting")
        import pygame
        from pygame.locals import OPENGL, DOUBLEBUF
        pygame.init()
        log("PYGAME_VERSION=" + str(pygame.version.ver))
        log("DISPLAY_DRIVER=" + str(pygame.display.get_driver()))
        screen = pygame.display.set_mode((960, 540), OPENGL | DOUBLEBUF)
        log("OPENGL_SURFACE=OK")
        import moderngl
        log("MODERNGL_VERSION=" + str(moderngl.__version__))
        ctx = moderngl.create_context()
        for key in ("GL_VERSION", "GL_VENDOR", "GL_RENDERER", "GL_SHADING_LANGUAGE_VERSION"):
            log(key + "=" + str(ctx.info.get(key)))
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
        vertices = ctx.buffer(b"\\x00\\x00\\x00\\x00\\x00\\x00\\x80?\\x00\\x00\\x80?\\x00\\x00\\x80?\\x00\\x00\\x00\\x00")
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
    except Exception:
        error_text = traceback.format_exc()
        log("RESULT=FAIL")
        log(error_text)
        if pygame is not None:
            show_failure(pygame, error_text)
    finally:
        try:
            if pygame is not None:
                pygame.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()

"""Minimal Android smoke test for Pygame + ModernGL.

This is deliberately not the Heaven3D runtime. It verifies whether the
packaged Android app can create an SDL/OpenGL window and a ModernGL context.
"""
import os
import traceback

LOG_PATH = os.path.join(os.path.dirname(__file__), "probe_result.txt")


def write_result(message):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as handle:
            handle.write(message + "\n")
    except Exception:
        pass
    print(message, flush=True)


def main():
    try:
        import pygame
        write_result("pygame=" + getattr(pygame, "version", object()).ver if hasattr(getattr(pygame, "version", None), "ver") else "pygame imported")
        pygame.init()
        flags = pygame.OPENGL | pygame.DOUBLEBUF
        pygame.display.set_mode((960, 540), flags)
        write_result("pygame_opengl_window=OK")

        import moderngl
        ctx = moderngl.create_context()
        write_result("moderngl_context=OK")
        write_result("gl_version=" + str(ctx.info.get("GL_VERSION", "unknown")))
        write_result("gl_renderer=" + str(ctx.info.get("GL_RENDERER", "unknown")))
        write_result("gl_vendor=" + str(ctx.info.get("GL_VENDOR", "unknown")))

        program = ctx.program(
            vertex_shader="""
                #version 330
                in vec2 in_position;
                void main() { gl_Position = vec4(in_position, 0.0, 1.0); }
            """,
            fragment_shader="""
                #version 330
                out vec4 fragColor;
                void main() { fragColor = vec4(0.15, 0.75, 0.35, 1.0); }
            """,
        )
        vertices = ctx.buffer(
            data=bytes([
                0, 0, 0, 0, 0, 0, 0, 0,
            ])
        )
        # Shader compilation is the important compatibility test. Rendering
        # a triangle is deferred until the actual Android GL profile is known.
        write_result("glsl_330_compile=OK")
        program.release()
        vertices.release()
        ctx.release()
        write_result("RESULT=PASS")
    except Exception:
        write_result("RESULT=FAIL")
        write_result(traceback.format_exc())
    finally:
        try:
            import pygame
            pygame.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()

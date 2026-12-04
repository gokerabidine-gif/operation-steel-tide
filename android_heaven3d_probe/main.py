"""Android OpenGL/ModernGL compatibility probe; not the full Heaven3D game."""
import os
import traceback

LOG_PATH = os.path.join(os.path.dirname(__file__), "probe_result.txt")


def log(message):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(str(message) + "\n")
    except Exception:
        pass
    print(message, flush=True)


def main():
    pygame = None
    try:
        import pygame
        from pygame.locals import OPENGL, DOUBLEBUF
        pygame.init()
        log("pygame_version=" + str(pygame.version.ver))
        log("display_driver=" + str(pygame.display.get_driver()))
        screen = pygame.display.set_mode((960, 540), OPENGL | DOUBLEBUF)
        log("opengl_surface=OK")
        import moderngl
        log("moderngl_version=" + str(moderngl.__version__))
        ctx = moderngl.create_context()
        log("GL_VERSION=" + str(ctx.info.get("GL_VERSION")))
        log("GL_VENDOR=" + str(ctx.info.get("GL_VENDOR")))
        log("GL_RENDERER=" + str(ctx.info.get("GL_RENDERER")))
        log("GLSL_VERSION=" + str(ctx.info.get("GL_SHADING_LANGUAGE_VERSION")))
        # Test the exact desktop shader profile required by Heaven3D.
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
        vertices = ctx.buffer(b"\x00\x00\x00\x00\x00\x00\x80?\x00\x00\x80?\x00\x00\x80?\x00\x00\x00\x00")
        vao = ctx.vertex_array(program, [(vertices, "2f", "in_pos")])
        ctx.clear(0.04, 0.06, 0.10)
        vao.render()
        pygame.display.flip()
        log("GLSL_330_COMPILE=PASS")
        log("RESULT=PASS")
        # Keep the rendered test visible briefly and accept Android quit events.
        clock = pygame.time.Clock()
        for _ in range(90):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
            clock.tick(30)
    except Exception:
        log("RESULT=FAIL")
        log(traceback.format_exc())
    finally:
        try:
            if pygame is not None:
                pygame.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()

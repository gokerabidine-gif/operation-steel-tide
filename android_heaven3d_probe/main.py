"""Android SDL/Pygame packaging smoke test; not the Heaven3D engine."""
import os
import traceback

LOG_PATH = os.path.join(os.path.dirname(__file__), "probe_result.txt")


def log(message):
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(message + "\n")
    except Exception:
        pass
    print(message, flush=True)


def main():
    try:
        import pygame
        pygame.init()
        screen = pygame.display.set_mode((960, 540))
        pygame.display.set_caption("Heaven3D Android SDL Probe")
        font = pygame.font.Font(None, 42)
        clock = pygame.time.Clock()
        log("pygame_version=" + str(pygame.version.ver))
        log("display_mode=OK")
        running = True
        frames = 0
        while running and frames < 180:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
            screen.fill((22, 35, 48))
            label = font.render("Android SDL / Pygame test", True, (235, 242, 248))
            screen.blit(label, (40, 50))
            detail = font.render("This is a compatibility test, not the full game.", True, (150, 205, 180))
            screen.blit(detail, (40, 110))
            pygame.display.flip()
            clock.tick(30)
            frames += 1
        log("frames_rendered=" + str(frames))
        log("RESULT=PASS")
    except Exception:
        log("RESULT=FAIL")
        log(traceback.format_exc())
    finally:
        try:
            import pygame
            pygame.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()

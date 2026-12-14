import os
import pygame

WIDTH, HEIGHT = 800, 600
LOADING_SECONDS = 2
DOLL_SIZE = (300, 500)
DOLL_POS = (40, 50)
ART_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art")

# "picture file name": "button name"
# The file names (on the left) must match your PNGs, without ".png".
# Later rows are drawn on top of earlier ones.
WARDROBE = {
    "shoes": {"shoe1": "sneakers", "shoe2": "slippers", "shoe3": "flats"},
    "pants": {"pant1": "leggings", "pant2": "jeans", "pant3": "skirt"},
    "shirts": {"shirt1": "red", "shirt2": "white", "shirt3": "black", "shirt4": "sweater"},
    "eyes": {"eye1": "option 1", "eye2": "option 2", "eye3": "option 3"},
    "hair": {"hair1": "curly", "hair2": "straight", "hair3": "short"},
}


def load_picture(name):
    """Load art/<name>.png and shrink or grow it to fit the doll area."""
    path = os.path.join(ART_FOLDER, name + ".png")
    if not os.path.exists(path):
        raise SystemExit(f"Missing picture: {path}")
    picture = pygame.image.load(path).convert_alpha()

    # keep the shape of the drawing, so nothing gets stretched
    scale = min(DOLL_SIZE[0] / picture.get_width(), DOLL_SIZE[1] / picture.get_height())
    size = (round(picture.get_width() * scale), round(picture.get_height() * scale))
    picture = pygame.transform.smoothscale(picture, size)

    layer = pygame.Surface(DOLL_SIZE, pygame.SRCALPHA)
    layer.blit(picture, picture.get_rect(center=layer.get_rect().center))
    return layer


def build_buttons():
    buttons = []
    for row, category in enumerate(reversed(list(WARDROBE))):   # hair at the top
        for column, name in enumerate(WARDROBE[category]):
            area = pygame.Rect(380 + column * 101, 60 + row * 108, 93, 55)
            buttons.append((area, category, name))
    return buttons


def draw_game(screen, font, pictures, outfit, buttons):
    screen.fill((253, 236, 242))
    pygame.draw.circle(screen, (255, 182, 205), (190, 300), 165)   # pink circle behind the girl
    screen.blit(pictures["base"], DOLL_POS)
    for category in WARDROBE:
        if outfit[category]:
            screen.blit(pictures[outfit[category]], DOLL_POS)

    for area, category, name in buttons:
        selected = outfit[category] == name
        pygame.draw.rect(screen, (255, 170, 195) if selected else (255, 255, 255), area, border_radius=12)
        pygame.draw.rect(screen, (190, 90, 130), area, 2, border_radius=12)
        label = font.render(WARDROBE[category][name], True, (70, 30, 50))
        screen.blit(label, label.get_rect(center=area.center))
        if area.x == 380:
            heading = font.render(category.upper(), True, (150, 60, 100))
            screen.blit(heading, (area.x, area.y - 28))

    pygame.draw.rect(screen, (190, 90, 130), screen.get_rect(), 10)   # window border


def draw_loading(screen, title_font, font, progress):
    """progress goes from 0 (empty bar) to 1 (full bar)."""
    screen.fill((253, 236, 242))

    title = title_font.render("TEEHEE", True, (150, 60, 100))
    screen.blit(title, title.get_rect(center=(WIDTH // 2, 220)))

    bar = pygame.Rect(200, 320, 400, 30)
    pygame.draw.rect(screen, (255, 255, 255), bar, border_radius=15)
    filled = int(bar.width * progress)
    if filled > 0:
        pygame.draw.rect(screen, (255, 140, 175), (bar.x, bar.y, filled, bar.height), border_radius=15)
    pygame.draw.rect(screen, (190, 90, 130), bar, 3, border_radius=15)

    label = font.render(f"Getting ready heeheh... {int(progress * 100)}%", True, (70, 30, 50))
    screen.blit(label, label.get_rect(center=(WIDTH // 2, 385)))

    pygame.draw.rect(screen, (190, 90, 130), screen.get_rect(), 10)   # window border


def loading_screen(screen, clock):
    """Show the loading screen. Returns False if the window was closed."""
    title_font = pygame.font.SysFont("georgia", 96)
    font = pygame.font.Font(None, 32)
    start = pygame.time.get_ticks()
    progress = 0

    while progress < 1:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        progress = min((pygame.time.get_ticks() - start) / (LOADING_SECONDS * 1000), 1)
        draw_loading(screen, title_font, font, progress)
        pygame.display.flip()
        clock.tick(60)

    return True


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Teehee")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 26)

    names = ["base"] + [name for choices in WARDROBE.values() for name in choices]
    pictures = {name: load_picture(name) for name in names}
    buttons = build_buttons()
    outfit = {category: None for category in WARDROBE}
    outfit["eyes"] = "eye2"   # start with eyes on (use the file name here)

    if not loading_screen(screen, clock):
        pygame.quit()
        return

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for area, category, name in buttons:
                    if area.collidepoint(event.pos):
                        # clicking what you're already wearing takes it off (except eyes)
                        if outfit[category] == name and category != "eyes":
                            outfit[category] = None
                        else:
                            outfit[category] = name

        draw_game(screen, font, pictures, outfit, buttons)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
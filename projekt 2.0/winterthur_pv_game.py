"""Sunny: a small game using BFE roof-potential data for Winterthur."""

from __future__ import annotations

import csv
import math
import random
from pathlib import Path
import pygame

WIDTH = 1000
HEIGHT = 600
FPS = 60
BUILDING_COUNT = 5
ROOFS_PER_GAME = 30
BUILDING_SPEED = 3
DATA_FILE = Path(__file__).with_name("solar_winterthur_stadt_clean.csv")

SKY = (135, 206, 235)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 50)
GREEN = (80, 180, 100)
DARK = (45, 55, 75)
BLUE = (50, 100, 180)
ROOF = (160, 100, 85)

BIRD_X = 150
BIRD_WIDTH = 55
BIRD_HEIGHT = 40
GRAVITY = 0.45
JUMP_STRENGTH = -8


def load_roofs(csv_path: Path) -> list[dict[str, float | str]]:
    """Load valid roof areas and BFE potential estimates from the clean CSV."""
    required_columns = {"flaeche", "stromertrag", "klasse"}
    roofs: list[dict[str, float | str]] = []
    skipped_rows = 0

    with csv_path.open(encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        missing_columns = required_columns - set(reader.fieldnames or [])
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"CSV-Spalten fehlen: {missing}")

        for row in reader:
            try:
                area = float(row["flaeche"])
                potential = float(row["stromertrag"])
            except (TypeError, ValueError):
                skipped_rows += 1
                continue

            if (
                not math.isfinite(area)
                or not math.isfinite(potential)
                or area <= 0
                or potential < 0
            ):
                skipped_rows += 1
                continue

            roofs.append(
                {
                    "area": area,
                    "potential": potential,
                    "class": row["klasse"] or "?",
                }
            )

    if skipped_rows:
        print(f"{skipped_rows} ungültige Dachzeilen wurden übersprungen.")
    if not roofs:
        raise ValueError(f"Keine gültigen Dachflächen in {csv_path}.")
    return roofs


def start_round(roof_data: list[dict[str, float | str]]) -> dict:
    selected_roofs = random.sample(roof_data, min(ROOFS_PER_GAME, len(roof_data)))
    buildings = []

    for index, roof in enumerate(selected_roofs[:BUILDING_COUNT]):
        buildings.append(
            {
                "x": 200 + index * 220,
                "height": random.randint(140, 260),
                "roof": roof,
                "pv": False,
                "active": True,
            }
        )

    sun_points = [
        {
            "x": random.randint(300, WIDTH + 500),
            "y": random.randint(100, 350),
            "collected": False,
        }
        for _ in range(5)
    ]

    return {
        "selected_roofs": selected_roofs,
        "next_roof": len(buildings),
        "buildings": buildings,
        "sun_points": sun_points,
        "bird_y": 250.0,
        "bird_velocity": 0.0,
        "score": 0,
        "discovered_roofs": 0,
        "pv_potential": 0.0,
        "game_over": False,
    }


def draw_bird(screen: pygame.Surface, x: int, y: int) -> None:
    pygame.draw.ellipse(screen, (40, 120, 220), (x, y, BIRD_WIDTH, BIRD_HEIGHT))
    pygame.draw.ellipse(screen, (20, 80, 170), (x + 10, y + 8, 28, 18))
    pygame.draw.circle(screen, WHITE, (x + 42, y + 12), 7)
    pygame.draw.circle(screen, DARK, (x + 44, y + 12), 3)
    pygame.draw.polygon(
        screen,
        YELLOW,
        [(x + 53, y + 18), (x + 68, y + 23), (x + 53, y + 28)],
    )


def draw_sun(screen: pygame.Surface) -> None:
    center = (850, 85)
    pygame.draw.circle(screen, YELLOW, center, 40)
    for angle in range(0, 360, 45):
        radians = math.radians(angle)
        start = (
            center[0] + int(48 * math.cos(radians)),
            center[1] + int(48 * math.sin(radians)),
        )
        end = (
            center[0] + int(62 * math.cos(radians)),
            center[1] + int(62 * math.sin(radians)),
        )
        pygame.draw.line(screen, YELLOW, start, end, 5)


def draw_city(screen: pygame.Surface, buildings: list[dict]) -> None:
    for building in buildings:
        if not building["active"]:
            continue

        x = int(building["x"])
        height = building["height"]
        roof_base_y = HEIGHT - 12 - height

        pygame.draw.rect(screen, (220, 190, 160), (x, roof_base_y, 150, height))
        pygame.draw.polygon(
            screen,
            ROOF,
            [(x - 5, roof_base_y), (x + 75, roof_base_y - 40), (x + 155, roof_base_y)],
        )

        for window_x in range(x + 15, x + 140, 35):
            for window_y in range(roof_base_y + 25, HEIGHT - 25, 45):
                pygame.draw.rect(screen, (100, 170, 210), (window_x, window_y, 18, 22))

        if building["pv"]:
            pygame.draw.rect(screen, BLUE, (x + 30, roof_base_y - 15, 85, 25))
            for line in range(1, 4):
                panel_x = x + 30 + line * 20
                pygame.draw.line(
                    screen,
                    WHITE,
                    (panel_x, roof_base_y - 15),
                    (panel_x, roof_base_y + 10),
                    2,
                )

        pygame.draw.rect(screen, GREEN, (x, HEIGHT - 12, 150, 12))


def draw_cloud(screen: pygame.Surface, x: int, y: int) -> None:
    pygame.draw.circle(screen, WHITE, (x, y), 25)
    pygame.draw.circle(screen, WHITE, (x + 30, y), 30)
    pygame.draw.circle(screen, WHITE, (x + 60, y), 25)


def draw_hud(
    screen: pygame.Surface,
    font: pygame.font.Font,
    game: dict,
) -> None:
    lines = (
        f"Punkte: {game['score']}    Entdeckte Dächer: {game['discovered_roofs']}",
        f"BFE-Potenzial: {game['pv_potential']:,.0f} kWh/Jahr",
        "LEERTASTE = höher fliegen",
    )
    for index, text in enumerate(lines):
        label = font.render(text, True, DARK)
        screen.blit(label, (20, 18 + index * 34))


def update_game(game: dict) -> None:
    game["bird_velocity"] += GRAVITY
    game["bird_y"] += game["bird_velocity"]
    if game["bird_y"] < 0 or game["bird_y"] > HEIGHT - 60:
        game["game_over"] = True
        return

    bird_rect = pygame.Rect(BIRD_X, int(game["bird_y"]), BIRD_WIDTH, BIRD_HEIGHT)
    for building in game["buildings"]:
        if not building["active"]:
            continue

        building["x"] -= BUILDING_SPEED
        roof_base_y = HEIGHT - 12 - building["height"]
        roof_rect = pygame.Rect(
            int(building["x"]),
            roof_base_y - 40,
            150,
            45,
        )

        if bird_rect.colliderect(roof_rect) and not building["pv"]:
            building["pv"] = True
            game["score"] += 100
            game["discovered_roofs"] += 1
            game["pv_potential"] += building["roof"]["potential"]

        if building["x"] < -170:
            if game["next_roof"] < len(game["selected_roofs"]):
                rightmost_x = max(
                    (
                        other["x"]
                        for other in game["buildings"]
                        if other["active"] and other is not building
                    ),
                    default=WIDTH,
                )
                building["x"] = rightmost_x + random.randint(190, 260)
                building["height"] = random.randint(140, 260)
                building["roof"] = game["selected_roofs"][game["next_roof"]]
                building["pv"] = False
                game["next_roof"] += 1
            else:
                building["active"] = False

    for sun in game["sun_points"]:
        sun["x"] -= BUILDING_SPEED
        if sun["x"] < -20:
            sun["x"] = WIDTH + random.randint(100, 500)
            sun["y"] = random.randint(100, 350)
            sun["collected"] = False

        sun_rect = pygame.Rect(int(sun["x"]) - 15, sun["y"] - 15, 30, 30)
        if bird_rect.colliderect(sun_rect) and not sun["collected"]:
            sun["collected"] = True
            game["score"] += 10

    if not any(building["active"] for building in game["buildings"]):
        game["game_over"] = True


def draw_game(
    screen: pygame.Surface,
    font: pygame.font.Font,
    big_font: pygame.font.Font,
    game: dict,
) -> None:
    screen.fill(SKY)
    draw_sun(screen)
    draw_cloud(screen, 200, 100)
    draw_cloud(screen, 550, 160)

    for sun in game["sun_points"]:
        if not sun["collected"]:
            pygame.draw.circle(
                screen,
                YELLOW,
                (int(sun["x"]), int(sun["y"])),
                12,
            )

    draw_city(screen, game["buildings"])
    draw_bird(screen, BIRD_X, int(game["bird_y"]))
    draw_hud(screen, font, game)

    if game["game_over"]:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        title = big_font.render("Flug beendet!", True, WHITE)
        roofs = font.render(
            f"Entdeckte Dächer: {game['discovered_roofs']}",
            True,
            YELLOW,
        )
        potential = font.render(
            f"PV-Potenzial: {game['pv_potential']:,.0f} kWh/Jahr",
            True,
            WHITE,
        )
        score = font.render(f"Gesamtpunkte: {game['score']}", True, WHITE)
        restart = font.render("R = neuer Flug    ESC = beenden", True, WHITE)

        screen.blit(title, (350, 190))
        screen.blit(roofs, (350, 270))
        screen.blit(potential, (310, 315))
        screen.blit(score, (390, 360))
        screen.blit(restart, (315, 420))


def main() -> None:
    roof_data = load_roofs(DATA_FILE)
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sunny – PV-Potenzial Winterthur")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 24, bold=True)
    big_font = pygame.font.SysFont("Arial", 45, bold=True)
    game = start_round(roof_data)
    running = True

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE and not game["game_over"]:
                    game["bird_velocity"] = JUMP_STRENGTH
                elif event.key == pygame.K_r and game["game_over"]:
                    game = start_round(roof_data)

        if not game["game_over"]:
            update_game(game)

        draw_game(screen, font, big_font, game)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()

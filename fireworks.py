"""
Animated minimal cartoon-style fireworks using Pygame.
Light blue and white palette with soft motion easing.
"""
import math
import os
import random
import sys
from dataclasses import dataclass
from typing import List

import pygame

# Basic configuration
SCREEN_SIZE = (900, 600)
BACKGROUND_TOP = (215, 236, 255)  # very light blue
BACKGROUND_BOTTOM = (185, 222, 255)  # slightly deeper blue
ROCKET_COLOR = (200, 230, 255)
SPARK_COLORS = [
    (255, 255, 255),
    (220, 240, 255),
    (180, 220, 255),
]
GRAVITY = 120.0


@dataclass
class Particle:
    position: pygame.Vector2
    velocity: pygame.Vector2
    radius: float
    life: float
    age: float = 0.0

    def update(self, dt: float) -> None:
        # Easing: slow start then smooth glide
        self.age += dt
        self.position += self.velocity * dt
        self.velocity.y += GRAVITY * dt * 0.35
        # Apply gentle drag to smooth motion
        self.velocity *= 0.98

    @property
    def alive(self) -> bool:
        return self.age < self.life

    def alpha(self) -> int:
        fade = max(0.0, 1.0 - self.age / self.life)
        return int(255 * (fade ** 1.6))


@dataclass
class Firework:
    position: pygame.Vector2
    velocity: pygame.Vector2
    exploded: bool = False
    sparks: List[Particle] = None

    def update(self, dt: float) -> None:
        if not self.exploded:
            # Slight curve to give a cartoony feel
            self.position += self.velocity * dt
            self.velocity.x += math.sin(pygame.time.get_ticks() * 0.001) * 8 * dt
            self.velocity.y += (GRAVITY * dt * -0.25)
            if self.velocity.y >= -20:  # peak reached
                self.exploded = True
                self.sparks = self._spawn_sparks()
        else:
            for spark in self.sparks:
                spark.update(dt)
            self.sparks = [s for s in self.sparks if s.alive]

    def _spawn_sparks(self) -> List[Particle]:
        sparks: List[Particle] = []
        count = random.randint(45, 70)
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(80, 220)
            vel = pygame.Vector2(math.cos(angle), math.sin(angle)) * speed
            spark = Particle(
                position=self.position.copy(),
                velocity=vel,
                radius=random.uniform(2.5, 4.5),
                life=random.uniform(1.2, 2.4),
            )
            sparks.append(spark)
        return sparks

    def draw(self, surface: pygame.Surface) -> None:
        if not self.exploded:
            pygame.draw.circle(surface, ROCKET_COLOR, self.position, 5)
            # subtle glow
            pygame.draw.circle(surface, (255, 255, 255), self.position, 12, 1)
        else:
            for spark in self.sparks:
                color = random.choice(SPARK_COLORS)
                alpha = spark.alpha()
                if alpha <= 0:
                    continue
                glow = pygame.Surface((spark.radius * 4, spark.radius * 4), pygame.SRCALPHA)
                pygame.draw.circle(
                    glow,
                    (*color, int(alpha * 0.35)),
                    (glow.get_width() // 2, glow.get_height() // 2),
                    int(spark.radius * 2),
                )
                glow_rect = glow.get_rect(center=spark.position)
                surface.blit(glow, glow_rect)
                pygame.draw.circle(surface, (*color, alpha), spark.position, spark.radius)


def draw_background(surface: pygame.Surface) -> None:
    width, height = surface.get_size()
    for y in range(height):
        t = y / height
        r = int(BACKGROUND_TOP[0] * (1 - t) + BACKGROUND_BOTTOM[0] * t)
        g = int(BACKGROUND_TOP[1] * (1 - t) + BACKGROUND_BOTTOM[1] * t)
        b = int(BACKGROUND_TOP[2] * (1 - t) + BACKGROUND_BOTTOM[2] * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (width, y))


def spawn_firework(width: int, height: int) -> Firework:
    x_pos = random.uniform(width * 0.2, width * 0.8)
    start = pygame.Vector2(x_pos, height + 10)
    velocity = pygame.Vector2(random.uniform(-40, 40), random.uniform(-480, -420))
    return Firework(start, velocity)


def main(headless: bool = False, duration: float = 6.0) -> None:
    if headless:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption("Smooth Sky Fireworks")
    clock = pygame.time.Clock()

    fireworks: List[Firework] = []
    spawn_timer = 0.0

    running = True
    elapsed = 0.0
    while running:
        dt = clock.tick(60) / 1000.0
        spawn_timer += dt
        elapsed += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        if spawn_timer > 0.9:
            fireworks.append(spawn_firework(*SCREEN_SIZE))
            spawn_timer = 0.0

        draw_background(screen)

        for fw in fireworks:
            fw.update(dt)
            fw.draw(screen)

        fireworks = [fw for fw in fireworks if (not fw.exploded) or fw.sparks]

        # subtle ground glow
        ground = pygame.Surface((SCREEN_SIZE[0], 120), pygame.SRCALPHA)
        pygame.draw.ellipse(ground, (200, 230, 255, 35), ground.get_rect())
        screen.blit(ground, (0, SCREEN_SIZE[1] - 80))

        pygame.display.flip()

        if headless and elapsed >= duration:
            running = False

    pygame.quit()


if __name__ == "__main__":
    headless_mode = "--headless" in sys.argv

    custom_duration = None
    for arg in sys.argv:
        if arg.startswith("--duration="):
            try:
                custom_duration = float(arg.split("=", 1)[1])
            except ValueError:
                custom_duration = None

    main(headless=headless_mode, duration=custom_duration or 6.0)

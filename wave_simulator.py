"""Finite-difference model for a damped circular membrane."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Membrane:
    """A square-grid approximation of a circular drumhead.

    The membrane follows u_tt + 2*gamma*u_t = c^2 * laplacian(u).
    A fixed rim is imposed with a circular mask and a zero boundary value.
    """

    size: int = 121
    wave_speed: float = 1.0
    damping: float = 0.12
    courant: float = 0.45
    radius: float = 1.0
    dt: float | None = None

    def __post_init__(self) -> None:
        if self.size < 15:
            raise ValueError("size must be at least 15")
        if self.wave_speed <= 0 or self.radius <= 0:
            raise ValueError("wave_speed and radius must be positive")
        if self.damping < 0:
            raise ValueError("damping cannot be negative")
        if not 0 < self.courant <= 1 / np.sqrt(2):
            raise ValueError("courant must be in (0, 1/sqrt(2)] for stability")

        self.coordinates = np.linspace(-self.radius, self.radius, self.size)
        self.dx = float(self.coordinates[1] - self.coordinates[0])
        self.dt = self.courant * self.dx / self.wave_speed if self.dt is None else self.dt
        if self.dt <= 0:
            raise ValueError("dt must be positive")
        x, y = np.meshgrid(self.coordinates, self.coordinates)
        self.mask = x * x + y * y <= self.radius * self.radius
        self.previous = np.zeros((self.size, self.size), dtype=float)
        self.current = np.zeros_like(self.previous)
        self.time = 0.0
        self.steps = 0
        self.strike()

    def strike(
        self,
        x: float = 0.0,
        y: float = 0.0,
        amplitude: float = 1.0,
        width: float = 0.09,
    ) -> None:
        """Add a smooth, localized displacement at normalized position (x, y)."""
        if width <= 0:
            raise ValueError("width must be positive")
        xx, yy = np.meshgrid(self.coordinates, self.coordinates)
        impulse = amplitude * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * width**2))
        # Apply the displacement to both time levels so a strike changes the
        # membrane position without inventing an unintended initial velocity.
        impulse *= self.mask
        self.current += impulse
        self.previous += impulse
        self.current[[0, -1], :] = 0
        self.current[:, [0, -1]] = 0

    def reset(self, x: float = 0.0, y: float = 0.0) -> None:
        self.previous.fill(0)
        self.current.fill(0)
        self.time = 0.0
        self.steps = 0
        self.strike(x=x, y=y)

    def step(self, count: int = 1) -> np.ndarray:
        """Advance the solution by ``count`` stable time steps."""
        if count < 1:
            raise ValueError("count must be at least 1")
        dt = float(self.dt)
        damping = self.damping * dt
        for _ in range(count):
            u = self.current
            laplacian = (
                u[2:, 1:-1] + u[:-2, 1:-1] + u[1:-1, 2:] + u[1:-1, :-2]
                - 4.0 * u[1:-1, 1:-1]
            ) / self.dx**2
            nxt = np.zeros_like(u)
            nxt[1:-1, 1:-1] = (
                2.0 * u[1:-1, 1:-1]
                - (1.0 - damping) * self.previous[1:-1, 1:-1]
                + (self.wave_speed * dt) ** 2 * laplacian
            ) / (1.0 + damping)
            nxt *= self.mask
            self.previous, self.current = self.current, nxt
            self.time += dt
            self.steps += 1
        return self.current

    @property
    def max_displacement(self) -> float:
        return float(np.max(np.abs(self.current)))

    def energy(self) -> float:
        """Return a grid-based kinetic-plus-potential energy estimate."""
        velocity = (self.current - self.previous) / float(self.dt)
        interior = self.mask
        grad_y, grad_x = np.gradient(self.current, self.dx)
        density = 0.5 * velocity**2 + 0.5 * self.wave_speed**2 * (grad_x**2 + grad_y**2)
        return float(np.sum(density[interior]) * self.dx**2)

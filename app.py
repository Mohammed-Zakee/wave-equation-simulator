"""Animate a damped drumhead using NumPy and Matplotlib."""
from __future__ import annotations

import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider

from wave_simulator import Membrane


class DrumApp:
    def __init__(self, size: int = 101, damping: float = 0.12, speed: float = 1.0):
        self.membrane = Membrane(size=size, damping=damping, wave_speed=speed)
        self.running = True
        self.figure = plt.figure(figsize=(11, 7), facecolor="#0b1020")
        self.axes = self.figure.add_axes((0.04, 0.17, 0.7, 0.78), projection="3d", facecolor="#0b1020")
        self.axes.set(xlim=(-1, 1), ylim=(-1, 1), zlim=(-1.1, 1.1),
                      xlabel="x", ylabel="y", zlabel="displacement")
        self.axes.tick_params(colors="#9ba9c5")
        self.axes.xaxis.label.set_color("#cbd5e1")
        self.axes.yaxis.label.set_color("#cbd5e1")
        self.axes.zaxis.label.set_color("#cbd5e1")
        self.axes.set_title("DRUMHEAD  /  DAMPED WAVE EQUATION", color="#e2e8f0", pad=18, fontsize=13)
        self.x, self.y = np.meshgrid(self.membrane.coordinates, self.membrane.coordinates)
        self.surface = self.axes.plot_surface(self.x, self.y, self.membrane.current,
                                              cmap="coolwarm", vmin=-1, vmax=1,
                                              linewidth=0, antialiased=True)
        self.info = self.figure.text(0.77, 0.77, "", color="#cbd5e1", family="monospace", fontsize=10)
        self.hint = self.figure.text(0.77, 0.56,
            "Click the surface\nto strike the drum.\n\nSpace: pause / play\nR: reset", color="#94a3b8", fontsize=10)

        damping_ax = self.figure.add_axes((0.78, 0.43, 0.18, 0.035), facecolor="#1e293b")
        self.damping_slider = Slider(damping_ax, "Damping", 0.0, 1.0, valinit=damping,
                                     color="#38bdf8", track_color="#334155")
        self.damping_slider.label.set_color("#cbd5e1")
        self.damping_slider.valtext.set_color("#cbd5e1")
        self.damping_slider.on_changed(self.set_damping)

        button_ax = self.figure.add_axes((0.79, 0.32, 0.16, 0.07))
        self.button = Button(button_ax, "Pause", color="#1e293b", hovercolor="#334155")
        self.button.label.set_color("#e2e8f0")
        self.button.on_clicked(self.toggle)
        self.figure.canvas.mpl_connect("button_press_event", self.on_click)
        self.figure.canvas.mpl_connect("key_press_event", self.on_key)
        self.animation = FuncAnimation(self.figure, self.update, interval=25, blit=False, cache_frame_data=False)

    def set_damping(self, value: float) -> None:
        self.membrane.damping = float(value)

    def toggle(self, _event=None) -> None:
        self.running = not self.running
        self.button.label.set_text("Pause" if self.running else "Play")

    def on_click(self, event) -> None:
        if event.inaxes is not self.axes or event.xdata is None or event.ydata is None:
            return
        if event.xdata**2 + event.ydata**2 <= 1:
            self.membrane.strike(x=event.xdata, y=event.ydata, amplitude=0.8, width=0.07)
            if not self.running:
                self.update(0)

    def on_key(self, event) -> None:
        if event.key == " ":
            self.toggle()
        elif event.key and event.key.lower() == "r":
            self.membrane.reset()
            self.running = True
            self.button.label.set_text("Pause")
            self.update(0)

    def update(self, _frame):
        if self.running:
            self.membrane.step(3)
        self.surface.remove()
        z = self.membrane.current
        self.surface = self.axes.plot_surface(self.x, self.y, z, cmap="coolwarm", vmin=-1, vmax=1,
                                              linewidth=0, antialiased=True)
        self.info.set_text(
            f"time   {self.membrane.time:6.2f} s\n"
            f"peak   {self.membrane.max_displacement:6.3f}\n"
            f"energy {self.membrane.energy():6.3f}\n"
            f"grid   {self.membrane.size} x {self.membrane.size}"
        )
        return self.surface, self.info

    def show(self) -> None:
        plt.show()


def main() -> None:
    parser = argparse.ArgumentParser(description="Animate a vibrating, damped circular drumhead.")
    parser.add_argument("--size", type=int, default=101, help="grid points per side (default: 101)")
    parser.add_argument("--damping", type=float, default=0.12, help="viscous damping coefficient")
    parser.add_argument("--speed", type=float, default=1.0, help="wave propagation speed")
    args = parser.parse_args()
    DrumApp(size=args.size, damping=args.damping, speed=args.speed).show()


if __name__ == "__main__":
    main()

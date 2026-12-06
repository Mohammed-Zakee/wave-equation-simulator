# Drumhead — a damped wave equation simulator

An interactive 3D simulation of a circular drum skin. Strike the membrane, watch waves travel to the fixed rim and reflect back, and adjust damping to hear the math with your eyes: undamped motion rings on, while a lossy membrane settles to rest.

## Live demo

**[Open the interactive browser simulator](https://mohammed-zakee.github.io/wave-equation-simulator/)** — no Python installation is needed for the live version. Click or tap the membrane to strike it, compare strike patterns, and adjust wave speed and damping. The browser demo uses a small JavaScript implementation of the same explicit finite-difference scheme as the Python solver below.

The desktop version is built with **NumPy** and **Matplotlib**. Its numerical core is a small, readable finite-difference solver; the app animates its 2D displacement field as a 3D surface. A dependency-free HTML/JavaScript version is included for GitHub Pages.

## Preview

The live view uses a blue-to-red diverging surface: blue and red show opposite displacement directions, and the circular edge remains clamped at zero. Click any point on the drum to add another strike.

## Run it

Python 3.10 or newer is recommended.

```bash
git clone https://github.com/Mohammed-Zakee/wave-equation-simulator.git
cd wave-equation-simulator
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Optional parameters:

```bash
python app.py --size 121 --damping 0.08 --speed 1.0
```

To view the static browser demo locally, open `index.html` in a modern browser.

Use a grid size of at least 15. Larger grids resolve more detail but take longer to animate. In the window, click inside the circular membrane to strike it, use the damping slider to tune energy loss, press **Space** or Pause/Play to control time, and press **R** to reset.

## The model

The displacement \(u(x,y,t)\) obeys the damped wave equation

\[
\frac{\partial^2 u}{\partial t^2} + 2\gamma\frac{\partial u}{\partial t} = c^2\nabla^2u,
\]

where \(c\) is wave speed and \(\gamma\) is the damping coefficient. Space is sampled on a uniform square grid, with points outside the unit-radius disk masked out. The outer edge is held at zero displacement (a fixed drum rim).

Time is advanced using a centered second-order finite difference for acceleration and a five-point stencil for the 2D Laplacian. The time step is selected from the Courant number \(r=c\,\Delta t/\Delta x\), which defaults to 0.45 and stays below the 2D explicit scheme's stability limit \(1/\sqrt{2}\). A smooth Gaussian displacement models each strike. Damping is applied in the centered update, so energy dissipates over time.

The solver is in `wave_simulator.py`; `app.py` contains the Matplotlib 3D animation and controls. You can also use the solver on its own:

```python
from wave_simulator import Membrane

membrane = Membrane(size=101, damping=0.12)
membrane.strike(x=0.35, y=0.0, amplitude=0.8)
field = membrane.step(10)  # NumPy array of displacement values
print(membrane.time, membrane.energy())
```

## Project idea

This project connects a classic partial differential equation to something you can see and interact with. It demonstrates how discretization turns a continuous physical model into a stable numerical method, and how to build a useful scientific visualization around a simulation core. Good next extensions include modal-frequency analysis, different membrane shapes and boundary conditions, and exporting animations.

## Dependencies

- NumPy
- Matplotlib

## License

MIT. See [LICENSE](LICENSE).

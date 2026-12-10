# Hodgkin–Huxley Action Potential Numerical Simulation (`LOLIGO-HH-1952`)

A deterministic **ANSI C89** numerical solver and interactive **Streamlit** electrophysiology visualizer modeling squid giant axon action potentials via the four-dimensional Hodgkin–Huxley ordinary differential equation (ODE) system.

---

## Repository Structure

```text
hodgkin-huxley-simulation/
├── Engine/
│   └── hh_sim.c                                  # Standalone C89 numerical core (Parts A, B, C)
├── Data/
│   ├── part_a_gating.csv                         # Steady-state gating & time constants [-100, 50] mV
│   ├── part_b_roots.csv                          # Bisection vs. Newton-Raphson V_rest convergence
│   ├── part_c_euler.csv                          # Explicit Euler time integration [0, 30] ms
│   └── part_c_rk4.csv                            # Classical RK4 time integration [0, 30] ms
├── Visualization/
│   ├── app.py                                    # Interactive Wet-Lab dashboard & 2D axon playback
│   └── requirements.txt                          # Python dependencies (Streamlit, Plotly, NumPy, Pandas)
├── Report/
│   ├── laporan_simulasi_numerik_potensial_aksi.tex  # IEEE conference LaTeX source
│   └── Neural_Simulation.pdf                     # Compiled academic report (PDF)
├── .gitignore
└── README.md
```

---

## Mathematical & Numerical Scope

The C89 core (`Engine/hh_sim.c`) solves the coupled membrane voltage and ion-channel gating ODEs using standard C libraries only (`<stdio.h>`, `<stdlib.h>`, `<math.h>`):

1. **Part A — Gating Kinetics & Singularity Guards:** Evaluates $\alpha_x(V), \beta_x(V)$, steady-state open probabilities $x_\infty(V)$, and time constants $\tau_x(V)$ for $x \in \{n, m, h\}$ over $V \in [-100, 50]\text{ mV}$ ($\Delta V = 0.5\text{ mV}$). Applies L'Hôpital's rule limits at $V = -55\text{ mV}$ ($\alpha_n \to 0.1\text{ ms}^{-1}$) and $V = -40\text{ mV}$ ($\alpha_m \to 1.0\text{ ms}^{-1}$) when $\vert{}V - V_{\text{sing}}\vert{} < 10^{-7}\text{ mV}$.
2. **Part B — Resting Potential ($V_{\text{rest}}$) Root-Finding:** Solves the zero-net-current equilibrium equation $F(V) = 0$ to tolerance $10^{-6}\text{ mV}$ using both **Bisection** on $[-80, -50]\text{ mV}$ and **Newton–Raphson** (central-difference derivative, $h = 10^{-6}\text{ mV}$) starting from $V^{(0)} = -65.0\text{ mV}$.
3. **Part C — Stiff ODE Time Integration:** Integrates the 4-ODE system over $t \in [0, 30]\text{ ms}$ ($\Delta t = 0.01\text{ ms}$) under a rectangular stimulus pulse $I_{\text{stim}} = 10\ \mu\text{A/cm}^2$ during $t \in [5, 6)\text{ ms}$, comparing first-order **Explicit Euler** against fourth-order **Runge–Kutta (RK4)**.

---

## Quick Start

### 1. Compile and Run the C89 Solver
```bash
cd Engine
gcc -std=c89 -Wall -Wextra -pedantic -O2 hh_sim.c -o hh_sim -lm
./hh_sim
```
Running `./hh_sim` without arguments uses the default specification parameters ($\Delta t = 0.01\text{ ms}$, $I_{\text{stim}} = 10\ \mu\text{A/cm}^2$ on $[5, 6)\text{ ms}$, $T_{\max} = 30\text{ ms}$) and writes all four CSV outputs to `../Data/`.

**Custom CLI Parameters:**
```bash
./hh_sim <dt_ms> <I_stim_uAcm2> <t_start_ms> <t_end_ms> <t_max_ms> <output_dir>
```

### 2. Launch the Interactive Visualizer
```bash
cd Visualization
pip install -r requirements.txt
streamlit run app.py
```
*(If `Engine/hh_sim` has not been compiled yet, `app.py` automatically invokes `gcc -std=c89 -pedantic` on startup.)*

---

## Dashboard Features (`Visualization/app.py`)

* **Bagian A, B & C Tabs:** Interactive Plotly curves for gating steady states, $\tau(V)$ kinetics, $F(V) = 0$ root convergence, and Euler vs. RK4 action potential waveforms.
* **2D Axon Chamber (Offline Playback):** Client-side 60 FPS HTML5 `<canvas>` driven directly by precomputed CSV trajectories, featuring a timeline scrubber (`0.00–30.00 ms`), playback speed selector (`0.1×` to `5×`), animated $m^3/h/n^4$ channel gates, and color-coded $\text{Na}^+$/$\text{K}^+$ ion flux.
* **Stiffness & Phase Lab:** $V\text{–}n$ phase-plane limit cycle, pointwise error $\vert{}V_{\text{RK4}} - V_{\text{Euler}}\vert{}$, and a one-click $\Delta t = 0.055\text{ ms}$ stiffness instability test.
* **Chamber Security Override:** Sidebar `SYSTEM OVERRIDE` dialog supporting alternate UI themes (`1225` / `natal` for Cryo-Festive snowfall mode, `npd` / `maincharacter` for high-contrast magenta mode, and `reset` to restore default Wet-Lab mode).

---

## Author

* **Immanuel Simorangkir** (`163251063`) — Teknik Robotika dan Kecerdasan Buatan, Universitas Airlangga
# Hodgkin-Huxley Action Potential Numerical Simulation

A numerical simulation of the **Hodgkin-Huxley squid giant axon model** written in strict **ANSI C (C89)** for core computation, paired with an interactive **Streamlit** wet-lab dashboard for telemetry, phase-plane analysis, and 2D ion-channel visualization.

---

## 📁 Project Structure

```text
Neural Simulation/
├── Engine/
│   └── hh_sim.c            # Standalone C89 numerical solver (Parts A, B, and C)
├── Data/
│   ├── part_a_gating.csv   # Steady-state gating variables & time constants [-100, 50] mV
│   ├── part_b_roots.csv    # Resting membrane potential V_rest (Bisection vs. Newton-Raphson)
│   ├── part_c_euler.csv    # Action potential trajectory (Explicit Euler, dt = 0.01 ms)
│   └── part_c_rk4.csv      # Action potential trajectory (4th-Order Runge-Kutta, dt = 0.01 ms)
├── Visualization/
│   ├── app.py              # Interactive Streamlit wet-lab dashboard & 2D axon visualizer
│   └── requirements.txt    # Python visualization dependencies
└── README.md
```

---

## 🧮 Mathematical & Numerical Overview

The simulation solves the 4-dimensional nonlinear space-clamped Hodgkin-Huxley ODE system ($V, n, m, h$) without external numerical libraries:

1. **Part A — Gating Steady-States & Time Constants:**
   Evaluates $n_\infty(V), m_\infty(V), h_\infty(V)$ and $\tau_n(V), \tau_m(V), \tau_h(V)$ across $V \in [-100, 50]\text{ mV}$ ($\Delta V = 0.5\text{ mV}$), applying L'Hôpital removable singularity limits at $V = -55\text{ mV}$ ($\alpha_n = 0.1$) and $V = -40\text{ mV}$ ($\alpha_m = 1.0$) when $|V - V_{\text{sing}}| < 10^{-7}$.
2. **Part B — Resting Potential ($V_{\text{rest}}$):**
   Finds the equilibrium root $F(V_{\text{rest}}) = 0$ to tolerance $10^{-6}\text{ mV}$ using both **Bisection** on $[-80, -50]\text{ mV}$ and **Newton-Raphson** from $V_0 = -70\text{ mV}$ (with central finite-difference $F'(V)$), feeding $(V_0, n_0, m_0, h_0)$ directly into Part C.
3. **Part C — Action Potential Dynamics:**
   Integrates the 4-ODE system over $0 \le t \le 30\text{ ms}$ ($\Delta t = 0.01\text{ ms}$, $t_k = k\Delta t$) under a square stimulus pulse $I_{\text{stim}} = 10\ \mu\text{A/cm}^2$ on $5 \le t < 6\text{ ms}$, comparing **Explicit Euler** against **Classical RK4**.

---

## 🚀 Quick Start

### 1. Compile & Run the C89 Core (`Engine/`)
```bash
cd Engine
gcc -std=c89 -Wall -Wextra -pedantic -O2 hh_sim.c -o hh_sim -lm
./hh_sim
```
This runs the default assignment parameters and writes all four CSV datasets into `../Data/`.

*(Optional CLI parameterization)*:
```bash
./hh_sim <dt> <I_stim> <t_pulse_start> <t_pulse_end> <t_max> [out_dir]
```

### 2. Launch the Interactive Dashboard (`Visualization/`)
```bash
cd ../Visualization
pip install -r requirements.txt
streamlit run app.py
```
Open `http://localhost:8501` in your browser to inspect:
- **Bagian A, B, C:** Interactive Plotly curves and root-finding comparison tables.
- **2D Axon Chamber:** Offline 60 FPS HTML5 Canvas playback with time scrubbing, speed control (`0.1x–5.0x`), animated $m^3/h/n^4$ protein gates, and color-coded $\text{Na}^+/\text{K}^+$ ion flux.
- **Stiffness & Phase Lab:** $V\text{–}n$ phase-plane limit cycle, pointwise error tracking, and a live $\Delta t = 0.055\text{ ms}$ Explicit Euler instability demo.
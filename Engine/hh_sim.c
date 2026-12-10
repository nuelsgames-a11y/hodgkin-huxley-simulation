/*
 * Project Akhir Metode Numerik: Simulasi Numerik Model Hodgkin-Huxley
 * Standar: ANSI C (C89)
 * Pustaka: stdio.h, stdlib.h, math.h
 *
 * Kompilasi (Linux / GCC):
 *   gcc -std=c89 -Wall -Wextra -pedantic -O2 hh_sim.c -o hh_sim -lm
 *
 * Eksekusi default (sesuai spesifikasi tugas):
 *   ./hh_sim
 *
 * Eksekusi dengan parameter kustom (untuk integrasi app.py):
 *   ./hh_sim <dt> <I_stim> <t_pulse_start> <t_pulse_end> <t_max> [out_dir]
 */

#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define NVAR 4

/* Parameter membran akson raksasa cumi-cumi (Hodgkin & Huxley, 1952) */
#define C_M   1.0     /* uF/cm^2 */
#define G_NA  120.0   /* mS/cm^2 */
#define G_K   36.0    /* mS/cm^2 */
#define G_L   0.3     /* mS/cm^2 */
#define E_NA  50.0    /* mV */
#define E_K   -77.0   /* mV */
#define E_L   -54.4   /* mV */

/* Parameter global stimulus agar kompatibel dengan prototipe Istim(double t) */
static double g_istim_amp = 10.0;
static double g_t_start   = 5.0;
static double g_t_end     = 6.0;

/* Prototipe fungsi sesuai kerangka tugas */
double alpha_n(double V);
double beta_n(double V);
double alpha_m(double V);
double beta_m(double V);
double alpha_h(double V);
double beta_h(double V);

double n_inf(double V);
double tau_n(double V);
double m_inf(double V);
double tau_m(double V);
double h_inf(double V);
double tau_h(double V);

double Istim(double t);

/* y[0] = V, y[1] = n, y[2] = m, y[3] = h (urutan Eq 1-4) */
void hh_rhs(double t, const double y[], double dydt[]);
void euler_step(double t, double y[], double dt);
void rk4_step(double t, double y[], double dt);

/* Bagian B: Pencarian akar potensial istirahat */
double F_rest(double V);
double dF_rest(double V);
double bisection(double a, double b, double tol, int maxit, int *iters_out);
double newton(double x0, double tol, int maxit, int *iters_out);

/* Generator keluaran CSV per bagian */
int run_part_a(const char *out_dir);
int run_part_b(const char *out_dir, double *v_rest_out);
int run_part_c(const char *out_dir, double v_rest, double dt, double t_max);

/* =========================================================================
 * Laju transisi gerbang ion (Eq 5 - Eq 10) dengan penanganan singularitas
 * ========================================================================= */

double alpha_n(double V)
{
    double u;
    u = V + 55.0;
    if (fabs(u) < 1e-7) {
        return 0.1; /* Limit L'Hopital pada V = -55 mV */
    }
    return (0.01 * u) / (1.0 - exp(-u / 10.0));
}

double beta_n(double V)
{
    return 0.125 * exp(-(V + 65.0) / 80.0);
}

double alpha_m(double V)
{
    double u;
    u = V + 40.0;
    if (fabs(u) < 1e-7) {
        return 1.0; /* Limit L'Hopital pada V = -40 mV */
    }
    return (0.1 * u) / (1.0 - exp(-u / 10.0));
}

double beta_m(double V)
{
    return 4.0 * exp(-(V + 65.0) / 18.0);
}

double alpha_h(double V)
{
    return 0.07 * exp(-(V + 65.0) / 20.0);
}

double beta_h(double V)
{
    return 1.0 / (1.0 + exp(-(V + 35.0) / 10.0));
}

/* =========================================================================
 * Nilai tunak dan konstanta waktu gerbang (Eq 11 - Eq 16)
 * ========================================================================= */

double n_inf(double V)
{
    double a, b;
    a = alpha_n(V);
    b = beta_n(V);
    return a / (a + b);
}

double tau_n(double V)
{
    return 1.0 / (alpha_n(V) + beta_n(V));
}

double m_inf(double V)
{
    double a, b;
    a = alpha_m(V);
    b = beta_m(V);
    return a / (a + b);
}

double tau_m(double V)
{
    return 1.0 / (alpha_m(V) + beta_m(V));
}

double h_inf(double V)
{
    double a, b;
    a = alpha_h(V);
    b = beta_h(V);
    return a / (a + b);
}

double tau_h(double V)
{
    return 1.0 / (alpha_h(V) + beta_h(V));
}

/* =========================================================================
 * Arus stimulus eksternal dan sistem PDB Hodgkin-Huxley (Eq 1 - Eq 4)
 * ========================================================================= */

double Istim(double t)
{
    if (t >= g_t_start && t < g_t_end) {
        return g_istim_amp;
    }
    return 0.0;
}

void hh_rhs(double t, const double y[], double dydt[])
{
    double V, n, m, h;
    double i_na, i_k, i_l;

    V = y[0];
    n = y[1];
    m = y[2];
    h = y[3];

    i_na = G_NA * m * m * m * h * (V - E_NA);
    i_k  = G_K  * n * n * n * n * (V - E_K);
    i_l  = G_L  * (V - E_L);

    dydt[0] = (Istim(t) - i_na - i_k - i_l) / C_M;
    dydt[1] = alpha_n(V) * (1.0 - n) - beta_n(V) * n;
    dydt[2] = alpha_m(V) * (1.0 - m) - beta_m(V) * m;
    dydt[3] = alpha_h(V) * (1.0 - h) - beta_h(V) * h;
}

void euler_step(double t, double y[], double dt)
{
    double dydt[NVAR];
    int i;

    hh_rhs(t, y, dydt);
    for (i = 0; i < NVAR; i++) {
        y[i] += dt * dydt[i];
    }
}

void rk4_step(double t, double y[], double dt)
{
    double k1[NVAR], k2[NVAR], k3[NVAR], k4[NVAR];
    double y_tmp[NVAR];
    int i;

    hh_rhs(t, y, k1);

    for (i = 0; i < NVAR; i++) {
        y_tmp[i] = y[i] + 0.5 * dt * k1[i];
    }
    hh_rhs(t + 0.5 * dt, y_tmp, k2);

    for (i = 0; i < NVAR; i++) {
        y_tmp[i] = y[i] + 0.5 * dt * k2[i];
    }
    hh_rhs(t + 0.5 * dt, y_tmp, k3);

    for (i = 0; i < NVAR; i++) {
        y_tmp[i] = y[i] + dt * k3[i];
    }
    hh_rhs(t + dt, y_tmp, k4);

    for (i = 0; i < NVAR; i++) {
        y[i] += (dt / 6.0) * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]);
    }
}

/* =========================================================================
 * Bagian B: Fungsi arus total tunak (Eq 17) & metode pencarian akar
 * ========================================================================= */

double F_rest(double V)
{
    double mi, hi, ni;
    mi = m_inf(V);
    hi = h_inf(V);
    ni = n_inf(V);

    return -G_NA * mi * mi * mi * hi * (V - E_NA)
           -G_K  * ni * ni * ni * ni * (V - E_K)
           -G_L  * (V - E_L);
}

double dF_rest(double V)
{
    double h;
    h = 1e-6;
    return (F_rest(V + h) - F_rest(V - h)) / (2.0 * h);
}

double bisection(double a, double b, double tol, int maxit, int *iters_out)
{
    double fa, fb, c, fc;
    int iter;

    fa = F_rest(a);
    fb = F_rest(b);
    c = 0.5 * (a + b);

    if (fa * fb > 0.0) {
        fprintf(stderr, "Error: Selang biseksi [%.2f, %.2f] tidak mengapit akar.\n", a, b);
        *iters_out = -1;
        return c;
    }

    for (iter = 1; iter <= maxit; iter++) {
        c = 0.5 * (a + b);
        fc = F_rest(c);

        if (fabs(fc) == 0.0 || 0.5 * (b - a) < tol) {
            *iters_out = iter;
            return c;
        }

        if (fa * fc < 0.0) {
            b = c;
            fb = fc;
        } else {
            a = c;
            fa = fc;
        }
    }

    *iters_out = maxit;
    return c;
}

double newton(double x0, double tol, int maxit, int *iters_out)
{
    double x, fx, dfx, dx;
    int iter;

    x = x0;
    for (iter = 1; iter <= maxit; iter++) {
        fx = F_rest(x);
        dfx = dF_rest(x);

        if (fabs(dfx) < 1e-14) {
            fprintf(stderr, "Error: Turunan mendekati nol pada Newton-Raphson.\n");
            *iters_out = -1;
            return x;
        }

        dx = fx / dfx;
        x -= dx;

        if (fabs(dx) < tol) {
            *iters_out = iter;
            return x;
        }
    }

    *iters_out = maxit;
    return x;
}

/* =========================================================================
 * Eksekusi Bagian A, Bagian B, dan Bagian C
 * ========================================================================= */

int run_part_a(const char *out_dir)
{
    char path[512];
    FILE *fp;
    int k, n_steps;
    double V;

    sprintf(path, "%s/part_a_gating.csv", out_dir);
    fp = fopen(path, "w");
    if (fp == NULL) {
        fprintf(stderr, "Gagal membuka %s untuk ditulis.\n", path);
        return 0;
    }

    fprintf(fp, "V_mV,n_inf,m_inf,h_inf,tau_n_ms,tau_m_ms,tau_h_ms\n");

    /* V dari -100 mV sampai 50 mV dengan langkah 0.5 mV -> 300 langkah (301 titik) */
    n_steps = 300;
    for (k = 0; k <= n_steps; k++) {
        V = -100.0 + 0.5 * (double)k;
        fprintf(fp, "%.6f,%.10f,%.10f,%.10f,%.10f,%.10f,%.10f\n",
                V,
                n_inf(V), m_inf(V), h_inf(V),
                tau_n(V), tau_m(V), tau_h(V));
    }

    fclose(fp);
    return 1;
}

int run_part_b(const char *out_dir, double *v_rest_out)
{
    char path[512];
    FILE *fp;
    int iter_bis, iter_newt;
    double v_bis, v_newt;
    double tol;
    int maxit;

    tol = 1e-6;
    maxit = 1000;

    v_bis  = bisection(-80.0, -50.0, tol, maxit, &iter_bis);
    v_newt = newton(-70.0, tol, maxit, &iter_newt);

    if (iter_bis < 0 || iter_newt < 0) {
        return 0;
    }

    *v_rest_out = v_newt;

    printf("=== BAGIAN B: PENCARIAN POTENSIAL ISTIRAHAT (tol = %.1e mV) ===\n", tol);
    printf("Biseksi [-80, -50] mV : V_rest = %.10f mV | Iterasi = %d | |F(V)| = %.3e\n",
           v_bis, iter_bis, fabs(F_rest(v_bis)));
    printf("Newton-Raphson (-70 mV): V_rest = %.10f mV | Iterasi = %d | |F(V)| = %.3e\n",
           v_newt, iter_newt, fabs(F_rest(v_newt)));
    printf("Kondisi Awal           : V0 = %.10f mV, n0 = %.10f, m0 = %.10f, h0 = %.10f\n\n",
           v_newt, n_inf(v_newt), m_inf(v_newt), h_inf(v_newt));

    sprintf(path, "%s/part_b_roots.csv", out_dir);
    fp = fopen(path, "w");
    if (fp == NULL) {
        fprintf(stderr, "Gagal membuka %s untuk ditulis.\n", path);
        return 0;
    }

    fprintf(fp, "method,V_rest_mV,iterations,abs_F_V,V0_mV,n0,m0,h0\n");
    fprintf(fp, "bisection,%.10f,%d,%.10e,%.10f,%.10f,%.10f,%.10f\n",
            v_bis, iter_bis, fabs(F_rest(v_bis)),
            v_bis, n_inf(v_bis), m_inf(v_bis), h_inf(v_bis));
    fprintf(fp, "newton_raphson,%.10f,%d,%.10e,%.10f,%.10f,%.10f,%.10f\n",
            v_newt, iter_newt, fabs(F_rest(v_newt)),
            v_newt, n_inf(v_newt), m_inf(v_newt), h_inf(v_newt));

    fclose(fp);
    return 1;
}

int run_part_c(const char *out_dir, double v_rest, double dt, double t_max)
{
    char path_euler[512], path_rk4[512];
    FILE *fp_euler, *fp_rk4;
    double y_euler[NVAR], y_rk4[NVAR];
    long k, n_steps;
    double t, g_na_val, g_k_val;
    double v_peak_euler, t_peak_euler;
    double v_peak_rk4, t_peak_rk4;

    sprintf(path_euler, "%s/part_c_euler.csv", out_dir);
    sprintf(path_rk4,   "%s/part_c_rk4.csv", out_dir);

    fp_euler = fopen(path_euler, "w");
    fp_rk4   = fopen(path_rk4, "w");
    if (fp_euler == NULL || fp_rk4 == NULL) {
        fprintf(stderr, "Gagal membuka berkas CSV Bagian C untuk ditulis.\n");
        if (fp_euler != NULL) fclose(fp_euler);
        if (fp_rk4 != NULL) fclose(fp_rk4);
        return 0;
    }

    /* Kondisi awal dari Bagian B */
    y_euler[0] = v_rest;
    y_euler[1] = n_inf(v_rest);
    y_euler[2] = m_inf(v_rest);
    y_euler[3] = h_inf(v_rest);

    y_rk4[0] = y_euler[0];
    y_rk4[1] = y_euler[1];
    y_rk4[2] = y_euler[2];
    y_rk4[3] = y_euler[3];

    v_peak_euler = y_euler[0];
    t_peak_euler = 0.0;
    v_peak_rk4   = y_rk4[0];
    t_peak_rk4   = 0.0;

    fprintf(fp_euler, "t_ms,V_mV,n,m,h,g_Na_mScm2,g_K_mScm2,I_stim_uAcm2\n");
    fprintf(fp_rk4,   "t_ms,V_mV,n,m,h,g_Na_mScm2,g_K_mScm2,I_stim_uAcm2\n");

    n_steps = (long)(t_max / dt + 0.5);

    for (k = 0; k <= n_steps; k++) {
        /* Hitung waktu sebagai t_k = k * dt agar awal & akhir pulsa tepat */
        t = (double)k * dt;

        /* Simpan state Euler pada t_k */
        g_na_val = G_NA * y_euler[2] * y_euler[2] * y_euler[2] * y_euler[3];
        g_k_val  = G_K  * y_euler[1] * y_euler[1] * y_euler[1] * y_euler[1];
        fprintf(fp_euler, "%.6f,%.10f,%.10f,%.10f,%.10f,%.10f,%.10f,%.6f\n",
                t, y_euler[0], y_euler[1], y_euler[2], y_euler[3],
                g_na_val, g_k_val, Istim(t));

        if (y_euler[0] > v_peak_euler) {
            v_peak_euler = y_euler[0];
            t_peak_euler = t;
        }

        /* Simpan state RK4 pada t_k */
        g_na_val = G_NA * y_rk4[2] * y_rk4[2] * y_rk4[2] * y_rk4[3];
        g_k_val  = G_K  * y_rk4[1] * y_rk4[1] * y_rk4[1] * y_rk4[1];
        fprintf(fp_rk4, "%.6f,%.10f,%.10f,%.10f,%.10f,%.10f,%.10f,%.6f\n",
                t, y_rk4[0], y_rk4[1], y_rk4[2], y_rk4[3],
                g_na_val, g_k_val, Istim(t));

        if (y_rk4[0] > v_peak_rk4) {
            v_peak_rk4 = y_rk4[0];
            t_peak_rk4 = t;
        }

        /* Majukan satu langkah dari t_k ke t_{k+1} */
        if (k < n_steps) {
            euler_step(t, y_euler, dt);
            rk4_step(t, y_rk4, dt);
        }
    }

    fclose(fp_euler);
    fclose(fp_rk4);

    printf("=== BAGIAN C: SIMULASI POTENSIAL AKSI (dt = %.4f ms, T = %.1f ms) ===\n", dt, t_max);
    printf("Pulsa Stimulus         : I_stim = %.2f uA/cm^2 pada [%.2f, %.2f) ms\n",
           g_istim_amp, g_t_start, g_t_end);
    printf("Puncak Potensial Euler : V_peak = %.6f mV pada t = %.4f ms\n", v_peak_euler, t_peak_euler);
    printf("Puncak Potensial RK4   : V_peak = %.6f mV pada t = %.4f ms\n\n", v_peak_rk4, t_peak_rk4);

    return 1;
}

int main(int argc, char *argv[])
{
    double dt, t_max, v_rest;
    const char *out_dir;

    /* Nilai default sesuai spesifikasi proyek */
    dt      = 0.01;
    t_max   = 30.0;
    out_dir = "../Data";

    if (argc >= 6) {
        dt          = atof(argv[1]);
        g_istim_amp = atof(argv[2]);
        g_t_start   = atof(argv[3]);
        g_t_end     = atof(argv[4]);
        t_max       = atof(argv[5]);
        if (argc >= 7) {
            out_dir = argv[6];
        }
        if (dt <= 0.0 || t_max <= 0.0) {
            fprintf(stderr, "Error: dt dan t_max harus bernilai positif.\n");
            return 1;
        }
    } else if (argc > 1 && argc < 6) {
        fprintf(stderr, "Penggunaan: %s [<dt> <I_stim> <t_start> <t_end> <t_max> [out_dir]]\n", argv[0]);
        return 1;
    }

    if (!run_part_a(out_dir)) {
        return 1;
    }
    if (!run_part_b(out_dir, &v_rest)) {
        return 1;
    }
    if (!run_part_c(out_dir, v_rest, dt, t_max)) {
        return 1;
    }

    printf("Selesai. Berkas CSV disimpan di direktori '%s':\n", out_dir);
    printf("  - part_a_gating.csv\n");
    printf("  - part_b_roots.csv\n");
    printf("  - part_c_euler.csv\n");
    printf("  - part_c_rk4.csv\n");

    return 0;
}
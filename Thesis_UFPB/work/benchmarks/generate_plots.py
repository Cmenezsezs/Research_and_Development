"""
Gera os gráficos de validação experimental do Capítulo 4 a partir dos resultados
produzidos por benchmarks/run_benchmark.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from attached_primes_nn import (
    ShallowRidgeNetwork,
    confluent_approximant,
    confluent_node_signal,
    estimate_ridge_directions_from_gradients,
)


plt.rcParams.update(
    {
        "font.size": 10.5,
        "axes.titlesize": 12,
        "axes.labelsize": 11,
        "legend.fontsize": 9.5,
        "axes.grid": True,
        "grid.alpha": 0.28,
        "figure.dpi": 150,
    }
)

COLORS = {2: "#1f5a8a", 3: "#d95f02", 4: "#1b9e77", "sep": "#6a3d9a"}


def plot_fig1_stability_loglog(sweep_df: pd.DataFrame, slopes_df: pd.DataFrame, sep_df: pd.DataFrame, out_path: Path) -> None:
    """Erro máximo nos nós vs. ruído delta em escala log-log (m=2,3,4 e nós separados)."""
    fig, ax = plt.subplots(figsize=(8.2, 5.4))

    for m in [2, 3, 4]:
        sub = sweep_df[sweep_df["m"] == m].sort_values("delta")
        slope_obs = slopes_df.loc[slopes_df["m"] == m, "observed_node_slope"].iloc[0]
        ax.loglog(
            sub["delta"],
            sub["max_node_error"],
            "o-",
            color=COLORS[m],
            linewidth=2.0,
            markersize=5.5,
            label=f"Confluente m={m} (incl. obs. {slope_obs:.3f} vs 1/{m}={1/m:.3f})",
        )
        ax.loglog(
            sub["delta"],
            sub["general_root_bound_from_max_coeff"],
            "--",
            color=COLORS[m],
            alpha=0.55,
            linewidth=1.2,
            label=f"Cota Teorema 4.7 (m={m})",
        )

    ax.loglog(
        sep_df["delta"],
        sep_df["max_node_error"],
        "s-.",
        color=COLORS["sep"],
        linewidth=1.8,
        markersize=5,
        label=r"Nós separados ($3e^x - 2e^{2x}$, taxa $O(\delta)$)",
    )

    ax.set_xlabel(r"Nível de ruído $\delta$ (uniforme em $[-\delta, \delta]$)")
    ax.set_ylabel(r"Erro máximo nos nós $\max_i |r_i - z_0|$ (300 sorteios)")
    ax.set_title("Estabilidade no Limite Confluente: Taxa Ótima $\\delta^{1/m}$ vs. Nós Separados")
    ax.legend(loc="lower left", frameon=True, framealpha=0.94, fontsize=8.2)
    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_fig2_vieta_vs_roots(sweep_df: pd.DataFrame, out_path: Path) -> None:
    """Contraste entre estabilidade linear nas coordenadas de Vieta (ideal) e ramificação 1/m nas raízes."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.6))

    for m in [2, 3, 4]:
        sub = sweep_df[sweep_df["m"] == m].sort_values("delta")
        ax1.loglog(
            sub["delta"],
            sub["max_coeff_error"],
            "o-",
            color=COLORS[m],
            linewidth=2.0,
            label=f"m={m} ($\\alpha={sub['alpha'].iloc[0]:.1e}$)",
        )
        ax2.loglog(
            sub["delta"],
            sub["max_node_error"],
            "o-",
            color=COLORS[m],
            linewidth=2.0,
            label=f"m={m} (taxa $\\delta^{{1/{m}}}$)",
        )

    ax1.set_title("Coordenadas do Ideal (Vieta): $\\|s' - s\\|_2 = O(\\delta)$")
    ax1.set_xlabel(r"Ruído $\delta$")
    ax1.set_ylabel(r"$\max \|s' - s\|_2$")
    ax1.legend(loc="lower right")

    ax2.set_title("Coordenadas dos Pesos (Primos Anexados): $O(\\delta^{1/m})$")
    ax2.set_xlabel(r"Ruído $\delta$")
    ax2.set_ylabel(r"$\max_i |r_i - 1|$")
    ax2.legend(loc="lower right")

    fig.suptitle("Seção 4.8.1: Regularidade no Ideal Anulador vs. Ramificação nos Primos Anexados", y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_fig3_confluent_approximants(th45_df: pd.DataFrame, out_path: Path) -> None:
    """Teorema 4.5: comparação f_eta vs f_0 e decaimento sup-norm O(eta^m)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.5))

    x = np.linspace(0.0, 1.0, 400)
    f0 = confluent_node_signal(x, m=3, a=0.0)
    ax1.plot(x, f0, "k-", linewidth=2.4, label=r"$f_0(x) = x^2/2$ (nó confluente $m=3$)")
    for eta, style in [(1.0, "--"), (0.5, "-."), (0.2, ":")]:
        f_eta, _, _ = confluent_approximant(x, m=3, eta=eta, a=0.0)
        ax1.plot(x, np.real(f_eta), style, linewidth=1.8, label=rf"$f_\eta(x)$ ($\eta={eta}$)")
    ax1.set_title(r"Aproximantes $f_\eta$ de 3 Neurônios vs. $f_0$ ($a=0$)")
    ax1.set_xlabel("x")
    ax1.set_ylabel("f(x)")
    ax1.legend(loc="upper left")

    sub_a0 = th45_df[th45_df["a"] == 0.0]
    for m in [2, 3, 4]:
        sub = sub_a0[sub_a0["m"] == m].sort_values("eta")
        ax2.loglog(sub["eta"], sub["sup_error_obs"], "o-", color=COLORS[m], linewidth=2.0, label=f"Erro obs. m={m}")
        ax2.loglog(sub["eta"], sub["theorem_4_5_bound"], "--", color=COLORS[m], alpha=0.6, label=f"Cota $\\frac{{1}}{{4}}\\eta^{m}$")

    ax2.set_title(r"Decaimento $\sup_{x\in[0,1]} |f_\eta(x) - f_0(x)| \leq \frac{1}{4}\eta^m$")
    ax2.set_xlabel(r"Separação dos pesos $\eta = d_H(\{a\}, W(f_\eta))$")
    ax2.set_ylabel("Erro sup-norm em [0, 1]")
    ax2.legend(loc="lower right", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_fig4_ridge_directions(ridge_df: pd.DataFrame, out_path: Path) -> None:
    """Seção 4.8: perfil direcional de aniquilação e supressão dos aniquiladores P_w."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.5))

    # Painel esquerdo: 1 neurônio ridge (sigmoide) em R^2, direção verdadeira theta = 30 graus
    theta_true = np.deg2rad(30.0)
    w_true = np.array([[np.cos(theta_true), np.sin(theta_true)]])
    net_1 = ShallowRidgeNetwork(weights=w_true, amplitudes=np.array([1.5]), biases=np.array([0.1]), activation="sigmoid")
    rng = np.random.default_rng(7)
    x_pts = rng.uniform(-1.0, 1.0, size=(200, 2))
    thetas, energies = estimate_ridge_directions_from_gradients(net_1, x_pts, n_angles=360)

    ax1.semilogy(np.rad2deg(thetas), np.maximum(energies, 1e-16), color="#1f5a8a", linewidth=2.0)
    ax1.axvline(30.0, color="#d95f02", linestyle="--", linewidth=1.6, label=r"Direção verdadeira $w$ ($30^\circ$)")
    ax1.set_title(r"Energia da Derivada Ortogonal $|(u(\theta)\cdot\nabla) f|^2$")
    ax1.set_xlabel(r"Ângulo $\theta$ (graus)")
    ax1.set_ylabel("Energia média (escala log)")
    ax1.legend(loc="upper right")

    # Painel direito: razão de supressão do operador composto D = prod (u_j · nabla)
    sig = ridge_df[ridge_df["activation"] == "sigmoid"].sort_values("num_neurons")
    tan = ridge_df[ridge_df["activation"] == "tanh"].sort_values("num_neurons")
    x_pos = np.arange(len(sig))
    width = 0.35

    ax2.bar(x_pos - width / 2, sig["suppression_ratio"], width, color="#1f5a8a", label="Sigmoide logística")
    ax2.bar(x_pos + width / 2, tan["suppression_ratio"], width, color="#1b9e77", label="tanh")
    ax2.set_yscale("log")
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels([f"n={n}" for n in sig["num_neurons"]])
    ax2.axhline(1e-4, color="#d95f02", linestyle="--", linewidth=1.2, label="Limiar de validação ($10^{-4}$)")
    ax2.set_title(r"Supressão do Aniquilador $\prod_j (u_j\cdot\nabla) f$ (Prop. 4.10)")
    ax2.set_xlabel("Número de neurônios ridge em $\\mathbb{R}^2$")
    ax2.set_ylabel("Razão RMS (ortogonal / controle)")
    ax2.legend(loc="upper left", fontsize=8.8)

    fig.tight_layout()
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> None:
    results_dir = ROOT_DIR / "results"
    fig_dir = results_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    sweep_df = pd.read_csv(results_dir / "stability_sweep.csv")
    slopes_df = pd.read_csv(results_dir / "loglog_slopes.csv")
    th45_df = pd.read_csv(results_dir / "confluent_approximants.csv")
    sep_df = pd.read_csv(results_dir / "separated_vs_confluent.csv")
    ridge_df = pd.read_csv(results_dir / "ridge_annihilators.csv")

    plot_fig1_stability_loglog(sweep_df, slopes_df, sep_df, fig_dir / "fig1_stability_loglog.png")
    plot_fig2_vieta_vs_roots(sweep_df, fig_dir / "fig2_vieta_vs_roots.png")
    plot_fig3_confluent_approximants(th45_df, fig_dir / "fig3_confluent_approximants.png")
    plot_fig4_ridge_directions(ridge_df, fig_dir / "fig4_ridge_directions.png")
    print(f"Gráficos gerados com sucesso em {fig_dir}")


if __name__ == "__main__":
    main()

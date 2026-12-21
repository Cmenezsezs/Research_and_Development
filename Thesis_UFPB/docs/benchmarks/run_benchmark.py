"""
Benchmark básico de validação experimental do Capítulo 4
("Sobre ideais primos anexados de módulos", Menezes, UFPB, 2016).

Executa quatro baterias de experimentos com dados sintéticos/experimentais:
  1. Reprodução da Seção 4.7 (Tabela 1, inclinações log-log 1/m, alpha = ||(A^0)^+||_2 e cota do Teorema 4.7).
  2. Verificação do Teorema 4.5 (aproximantes confluentes f_eta, distância de Hausdorff e cota sup-norm O(eta^m)).
  3. Identificabilidade e contraste de estabilidade: rede exponencial separada (O(delta)) vs. nó confluente (O(delta^{1/m})).
  4. Redes ridge suaves em R^2 (Seção 4.8, Proposição 4.10): aniquilação por operadores direcionais P_w.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from attached_primes_nn import (
    ShallowExponentialNetwork,
    ShallowRidgeNetwork,
    composed_directional_annihilator_fd,
    confluent_approximant,
    confluent_node_signal,
    corollary_4_6_lower_bound,
    exact_characteristic_coeffs,
    general_root_bound_from_coeff_error,
    hankel_amplification_alpha,
    hausdorff_distance,
    prony_ls_estimate,
    theorem_4_5_sup_bound,
    theorem_4_7_bounds,
)


THESIS_TABLE1_REF = {
    (2, 1e-10): {"coeff": 1.6e-9, "node": 7.6e-6},
    (2, 1e-6): {"coeff": 1.4e-5, "node": 7.0e-4},
    (3, 1e-10): {"coeff": 4.4e-7, "node": 1.0e-3},
    (3, 1e-6): {"coeff": 4.3e-3, "node": 2.7e-2},
    (4, 1e-12): {"coeff": 1.0e-6, "node": 4.4e-3},
    (4, 1e-8): {"coeff": 9.7e-3, "node": 5.1e-2},
}

THESIS_ALPHA_REF = {2: 17.9, 3: 1.9e3, 4: 2.2e5}
THESIS_SLOPE_REF = {2: 0.499, 3: 0.345, 4: 0.258}


def run_section_4_7_benchmark(
    n_points: int = 40,
    n_trials: int = 300,
    seed: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """
    Reproduz o protocolo exato da Seção 4.7:
      f_0(x) = x^{m-1} / (m-1)! em [0, 1], N = 40 pontos equiespaçados (h = 1/39),
      ruído i.i.d. uniforme em [-delta, delta], 300 sorteios por delta.
    """
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 1.0, n_points)
    h = t[1] - t[0]

    delta_grids = {
        2: np.logspace(-10, -6, 9),
        3: np.logspace(-10, -6, 9),
        4: np.logspace(-12, -8, 9),
    }

    sweep_rows = []
    table1_rows = []
    slope_rows = []
    all_within_general_bound = True
    alpha_checks = {}

    for m, deltas in delta_grids.items():
        y_exact = confluent_node_signal(t, m=m, a=0.0)
        s_exact = exact_characteristic_coeffs(m=m, z0=1.0)
        alpha = hankel_amplification_alpha(y_exact, m=m)
        alpha_ref = THESIS_ALPHA_REF[m]
        alpha_rel_err = abs(alpha - alpha_ref) / alpha_ref
        alpha_checks[f"m={m}"] = {
            "computed_alpha": round(alpha, 4),
            "thesis_ref_alpha": alpha_ref,
            "relative_diff": round(alpha_rel_err, 4),
            "pass": bool(alpha_rel_err < 0.05),
        }

        max_node_errors_for_slope = []
        max_coeff_errors_for_slope = []

        for delta in deltas:
            max_coeff_err = 0.0
            max_node_err = 0.0
            bound_violations = 0

            for _ in range(n_trials):
                noise = rng.uniform(-delta, delta, size=n_points)
                y_noisy = y_exact + noise
                res = prony_ls_estimate(y_noisy, m=m, h=h)
                coeff_err = float(np.linalg.norm(res.coeffs - s_exact, ord=2))
                node_err = float(np.max(np.abs(res.roots - 1.0)))
                gen_bound = general_root_bound_from_coeff_error(coeff_err, m=m, z0=1.0)

                if node_err > gen_bound * (1.0 + 1e-12):
                    bound_violations += 1
                    all_within_general_bound = False

                if coeff_err > max_coeff_err:
                    max_coeff_err = coeff_err
                if node_err > max_node_err:
                    max_node_err = node_err

            th47 = theorem_4_7_bounds(y_exact, m=m, delta=float(delta), z0=1.0)
            cor46 = corollary_4_6_lower_bound(m=m, delta=float(delta), a=0.0)
            emp_gen_bound = general_root_bound_from_coeff_error(max_coeff_err, m=m, z0=1.0)

            max_node_errors_for_slope.append(max_node_err)
            max_coeff_errors_for_slope.append(max_coeff_err)

            sweep_rows.append(
                {
                    "m": m,
                    "delta": float(delta),
                    "alpha": alpha,
                    "max_coeff_error": max_coeff_err,
                    "max_node_error": max_node_err,
                    "general_root_bound_from_max_coeff": emp_gen_bound,
                    "theorem_4_7_coeff_bound": th47.coeff_bound,
                    "theorem_4_7_root_bound": th47.root_bound_general,
                    "corollary_4_6_lower_bound_weights": cor46,
                    "delta_le_delta0": th47.condition_delta_le_delta0,
                    "C_delta_le_1": th47.condition_C_delta_le_1,
                    "bound_violations": bound_violations,
                }
            )

            # Verifica se este (m, delta) está na Tabela 1 da dissertação
            for (ref_m, ref_d), ref_vals in THESIS_TABLE1_REF.items():
                if m == ref_m and np.isclose(delta, ref_d, rtol=1e-6, atol=0.0):
                    table1_rows.append(
                        {
                            "m": m,
                            "delta": float(delta),
                            "max_coeff_err_obs": max_coeff_err,
                            "max_coeff_err_thesis": ref_vals["coeff"],
                            "ratio_coeff_obs_to_thesis": max_coeff_err / ref_vals["coeff"],
                            "max_node_err_obs": max_node_err,
                            "max_node_err_thesis": ref_vals["node"],
                            "ratio_node_obs_to_thesis": max_node_err / ref_vals["node"],
                            "within_general_bound": bound_violations == 0,
                        }
                    )

        # Ajuste linear em escala log-log ao longo das 4 décadas
        log_d = np.log10(deltas)
        node_slope, node_intercept = np.polyfit(log_d, np.log10(max_node_errors_for_slope), 1)
        coeff_slope, coeff_intercept = np.polyfit(log_d, np.log10(max_coeff_errors_for_slope), 1)
        theoretical_slope = 1.0 / m

        slope_rows.append(
            {
                "m": m,
                "theoretical_node_slope": theoretical_slope,
                "thesis_node_slope": THESIS_SLOPE_REF[m],
                "observed_node_slope": float(node_slope),
                "node_slope_abs_diff_vs_theory": abs(float(node_slope) - theoretical_slope),
                "observed_coeff_slope": float(coeff_slope),
                "theoretical_coeff_slope": 1.0,
                "alpha": alpha,
                "slope_pass": bool(abs(float(node_slope) - theoretical_slope) < 0.03),
                "coeff_linear_pass": bool(abs(float(coeff_slope) - 1.0) < 0.03),
            }
        )

    sweep_df = pd.DataFrame(sweep_rows)
    table1_df = pd.DataFrame(table1_rows)
    slopes_df = pd.DataFrame(slope_rows)

    summary = {
        "n_points": n_points,
        "n_trials": n_trials,
        "all_runs_within_general_bound": all_within_general_bound,
        "alpha_checks": alpha_checks,
        "all_slopes_pass": bool(slopes_df["slope_pass"].all()),
        "all_coeff_slopes_linear_pass": bool(slopes_df["coeff_linear_pass"].all()),
    }
    return sweep_df, table1_df, slopes_df, summary


def run_theorem_4_5_benchmark() -> tuple[pd.DataFrame, dict]:
    """
    Valida o Teorema 4.5 (aproximantes de m neurônios de um nó confluente):
      - f_eta(x) é real
      - distância de Hausdorff d_H({a}, W(f_eta)) = eta
      - sup_{x in [0,1]} |f_eta(x) - f_0(x)| <= (1/4) * exp(max(a, 0)) * eta^m
    """
    x_grid = np.linspace(0.0, 1.0, 2001)
    etas = [0.02, 0.05, 0.1, 0.25, 0.5, 1.0]
    rows = []

    for m in [2, 3, 4]:
        for a in [0.0, 0.5]:
            f0 = confluent_node_signal(x_grid, m=m, a=a)
            for eta in etas:
                f_eta, weights, _ = confluent_approximant(x_grid, m=m, eta=eta, a=a)
                max_imag = float(np.max(np.abs(np.imag(f_eta))))
                sup_err = float(np.max(np.abs(np.real(f_eta) - f0)))
                bound = theorem_4_5_sup_bound(m=m, eta=eta, a=a)
                d_h = hausdorff_distance(np.array([a]), weights)

                rows.append(
                    {
                        "m": m,
                        "a": a,
                        "eta": eta,
                        "hausdorff_dist": d_h,
                        "max_imag_part": max_imag,
                        "sup_error_obs": sup_err,
                        "theorem_4_5_bound": bound,
                        "ratio_err_to_bound": sup_err / bound,
                        "bound_holds": bool(sup_err <= bound * (1.0 + 1e-12)),
                        "is_real": bool(max_imag < 1e-9),
                        "hausdorff_exact": bool(np.isclose(d_h, eta, rtol=1e-12)),
                    }
                )

    df = pd.DataFrame(rows)
    summary = {
        "all_bounds_hold": bool(df["bound_holds"].all()),
        "all_real": bool(df["is_real"].all()),
        "all_hausdorff_exact": bool(df["hausdorff_exact"].all()),
    }
    return df, summary


def run_separated_identifiability_benchmark(
    n_points: int = 40,
    n_trials: int = 200,
    seed: int = 123,
) -> tuple[pd.DataFrame, dict]:
    """
    Valida o Teorema 4.2 (identificabilidade) e contrasta a estabilidade de nós
    separados (taxa linear O(delta)) com o limite confluente (O(delta^{1/m})).
    Usa o exemplo da Seção 4.5: f(x) = 3 e^x - 2 e^{2x} (w = [1, 2]).
    """
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 1.0, n_points)
    h = t[1] - t[0]

    net = ShallowExponentialNetwork(weights=np.array([1.0, 2.0]), amplitudes=np.array([3.0, -2.0]))
    y_exact = np.real(net(t))
    z_exact = np.exp(np.array([1.0, 2.0]) * h)

    # Sem ruído: recuperação exata dos pesos (identificabilidade)
    res_clean = prony_ls_estimate(y_exact, m=2, h=h)
    clean_weight_err = hausdorff_distance(res_clean.exponents, np.array([1.0, 2.0]))

    deltas = np.logspace(-10, -6, 9)
    rows = []
    for delta in deltas:
        max_node_err = 0.0
        max_weight_err = 0.0
        for _ in range(n_trials):
            y_noisy = y_exact + rng.uniform(-delta, delta, size=n_points)
            res = prony_ls_estimate(y_noisy, m=2, h=h)
            node_err = hausdorff_distance(res.roots, z_exact)
            weight_err = hausdorff_distance(res.exponents, np.array([1.0, 2.0]))
            max_node_err = max(max_node_err, node_err)
            max_weight_err = max(max_weight_err, weight_err)
        rows.append(
            {
                "regime": "separated_2_neurons",
                "delta": float(delta),
                "max_node_error": max_node_err,
                "max_weight_error": max_weight_err,
            }
        )

    df = pd.DataFrame(rows)
    sep_slope, _ = np.polyfit(np.log10(df["delta"]), np.log10(df["max_node_error"]), 1)
    summary = {
        "example": "f(x) = 3*exp(x) - 2*exp(2x)",
        "noiseless_weight_hausdorff_error": clean_weight_err,
        "noiseless_identifiability_pass": bool(clean_weight_err < 1e-10),
        "separated_loglog_slope": float(sep_slope),
        "separated_linear_stability_pass": bool(abs(float(sep_slope) - 1.0) < 0.05),
    }
    return df, summary


def run_section_4_8_ridge_benchmark(seed: int = 7) -> tuple[pd.DataFrame, dict]:
    """
    Valida a Proposição 4.10 e o Corolário 4.11 (redes ridge suaves em R^2):
    para f(x) = sum_{j=1}^n c_j sigma(<w_j, x> + b_j), o operador composto
    D = prod_{j=1}^n (u_j · ∇), com <u_j, w_j> = 0, anula f, enquanto uma
    composição com direções aleatórias não ortogonais não anula f.
    """
    rng = np.random.default_rng(seed)
    x_eval = rng.uniform(-0.8, 0.8, size=(120, 2))

    configs = [
        {
            "name": "ridge_1_neuron",
            "weights": [[1.0, 0.5]],
            "amplitudes": [1.5],
            "biases": [0.2],
        },
        {
            "name": "ridge_2_neurons",
            "weights": [[1.0, 0.3], [-0.4, 1.2]],
            "amplitudes": [1.2, -0.9],
            "biases": [0.1, -0.3],
        },
        {
            "name": "ridge_3_neurons",
            "weights": [[1.0, 0.0], [0.5, 0.8660254], [-0.5, 0.8660254]],
            "amplitudes": [1.0, -0.8, 0.6],
            "biases": [0.0, 0.2, -0.1],
        },
    ]

    rows = []
    for activation in ["sigmoid", "tanh"]:
        for cfg in configs:
            net = ShallowRidgeNetwork(
                weights=np.array(cfg["weights"], dtype=np.float64),
                amplitudes=np.array(cfg["amplitudes"], dtype=np.float64),
                biases=np.array(cfg["biases"], dtype=np.float64),
                activation=activation,
            )
            u_orth = net.orthogonal_directions_2d()
            # Direções de controle não ortogonais (rotacionadas de 45 graus)
            rot45 = np.array([[np.cos(np.pi / 4), -np.sin(np.pi / 4)], [np.sin(np.pi / 4), np.cos(np.pi / 4)]])
            u_non_orth = (rot45 @ u_orth.T).T

            eps = 2e-3 if len(u_orth) == 3 else 1e-3
            ann_vals = composed_directional_annihilator_fd(net, x_eval, u_orth, eps=eps)
            ctrl_vals = composed_directional_annihilator_fd(net, x_eval, u_non_orth, eps=eps)

            ann_rms = float(np.sqrt(np.mean(ann_vals ** 2)))
            ctrl_rms = float(np.sqrt(np.mean(ctrl_vals ** 2)))
            ratio = ann_rms / max(ctrl_rms, 1e-15)

            rows.append(
                {
                    "activation": activation,
                    "config": cfg["name"],
                    "num_neurons": len(cfg["amplitudes"]),
                    "annihilator_rms": ann_rms,
                    "non_orthogonal_control_rms": ctrl_rms,
                    "suppression_ratio": ratio,
                    "annihilation_pass": bool(ratio < 1e-4),
                }
            )

    df = pd.DataFrame(rows)
    summary = {
        "all_ridge_annihilations_pass": bool(df["annihilation_pass"].all()),
        "max_suppression_ratio": float(df["suppression_ratio"].max()),
    }
    return df, summary


def save_experimental_datasets(data_dir: Path, seed: int = 42) -> None:
    """Salva amostras dos dados experimentais usados nos benchmarks em JSON."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 1.0, 40)
    datasets = {
        "metadata": {
            "source": "Capítulo 4 - Sobre ideais primos anexados de módulos (Menezes, UFPB, 2016)",
            "sampling_points_N": 40,
            "interval": [0.0, 1.0],
            "step_h": float(t[1] - t[0]),
            "seed": seed,
        },
        "t_grid": t.tolist(),
        "confluent_signals": {},
        "separated_example_3ex_minus_2e2x": {},
    }

    for m, delta in [(2, 1e-6), (3, 1e-6), (4, 1e-8)]:
        y_clean = confluent_node_signal(t, m=m, a=0.0)
        y_noisy = y_clean + rng.uniform(-delta, delta, size=len(t))
        f_eta, w_eta, _ = confluent_approximant(t, m=m, eta=0.1, a=0.0)
        datasets["confluent_signals"][f"m={m}"] = {
            "delta_example": delta,
            "y_clean": y_clean.tolist(),
            "y_noisy": y_noisy.tolist(),
            "f_eta_0.1_real": np.real(f_eta).tolist(),
            "weights_eta_0.1_real": np.real(w_eta).tolist(),
            "weights_eta_0.1_imag": np.imag(w_eta).tolist(),
        }

    net_sep = ShallowExponentialNetwork(weights=np.array([1.0, 2.0]), amplitudes=np.array([3.0, -2.0]))
    y_sep = np.real(net_sep(t))
    datasets["separated_example_3ex_minus_2e2x"] = {
        "weights": [1.0, 2.0],
        "amplitudes": [3.0, -2.0],
        "y_clean": y_sep.tolist(),
        "y_noisy_1e-6": (y_sep + rng.uniform(-1e-6, 1e-6, size=len(t))).tolist(),
    }

    data_dir.mkdir(parents=True, exist_ok=True)
    with open(data_dir / "experimental_datasets.json", "w", encoding="utf-8") as f:
        json.dump(datasets, f, indent=2)


def main() -> None:
    data_dir = ROOT_DIR / "data"
    results_dir = ROOT_DIR / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    print("1/4 Gerando e salvando dados experimentais...")
    save_experimental_datasets(data_dir)

    print("2/4 Executando Benchmark da Seção 4.7 (Tabela 1, inclinações log-log, Teorema 4.7)...")
    sweep_df, table1_df, slopes_df, sec47_summary = run_section_4_7_benchmark()
    sweep_df.to_csv(results_dir / "stability_sweep.csv", index=False)
    table1_df.to_csv(results_dir / "table1_reproduction.csv", index=False)
    slopes_df.to_csv(results_dir / "loglog_slopes.csv", index=False)

    print("3/4 Executando Benchmark do Teorema 4.5 (aproximantes confluentes) e Teorema 4.2 (nós separados)...")
    th45_df, th45_summary = run_theorem_4_5_benchmark()
    th45_df.to_csv(results_dir / "confluent_approximants.csv", index=False)

    sep_df, sep_summary = run_separated_identifiability_benchmark()
    sep_df.to_csv(results_dir / "separated_vs_confluent.csv", index=False)

    print("4/4 Executando Benchmark da Seção 4.8 (redes ridge suaves e aniquiladores P_w)...")
    ridge_df, ridge_summary = run_section_4_8_ridge_benchmark()
    ridge_df.to_csv(results_dir / "ridge_annihilators.csv", index=False)

    overall_pass = all(
        [
            sec47_summary["all_runs_within_general_bound"],
            sec47_summary["all_slopes_pass"],
            sec47_summary["all_coeff_slopes_linear_pass"],
            all(v["pass"] for v in sec47_summary["alpha_checks"].values()),
            th45_summary["all_bounds_hold"],
            th45_summary["all_real"],
            th45_summary["all_hausdorff_exact"],
            sep_summary["noiseless_identifiability_pass"],
            sep_summary["separated_linear_stability_pass"],
            ridge_summary["all_ridge_annihilations_pass"],
        ]
    )

    full_summary = {
        "overall_validation_pass": overall_pass,
        "section_4_7_stability": sec47_summary,
        "theorem_4_5_confluent_approximants": th45_summary,
        "theorem_4_2_separated_identifiability": sep_summary,
        "section_4_8_ridge_annihilators": ridge_summary,
    }

    with open(results_dir / "benchmark_summary.json", "w", encoding="utf-8") as f:
        json.dump(full_summary, f, indent=2, ensure_ascii=False)

    print("\n=== RESUMO DA VALIDAÇÃO ===")
    print(f"Status global: {'PASS' if overall_pass else 'FAIL'}")
    print("\nTabela 1 (Reprodução vs. Dissertação):")
    print(table1_df.to_string(index=False))
    print("\nInclinações log-log (Erro nos nós vs. delta):")
    print(slopes_df[["m", "theoretical_node_slope", "thesis_node_slope", "observed_node_slope", "observed_coeff_slope", "alpha"]].to_string(index=False))
    print("\nAniquiladores Ridge (Seção 4.8):")
    print(ridge_df[["activation", "config", "annihilator_rms", "non_orthogonal_control_rms", "suppression_ratio", "annihilation_pass"]].to_string(index=False))


if __name__ == "__main__":
    main()

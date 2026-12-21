"""
Estimador de Prony por mínimos quadrados e cotas de estabilidade (Seção 4.6.2 e 4.7).
Implementa o Teorema 4.7, Corolário 4.6 e Corolário 4.8 do Capítulo 4.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
import numpy as np


@dataclass
class PronyResult:
    """Resultado da estimação de Prony por mínimos quadrados."""

    coeffs: np.ndarray  # s' = [s'_0, s'_1, ..., s'_{m-1}]
    roots: np.ndarray  # r_1, ..., r_m (raízes de z^m + sum_{i<m} s'_i z^i)
    exponents: np.ndarray  # (1/h) * log(r_i)
    residual_norm: float  # ||A' s' + b'||_2


@dataclass
class Theorem47Bounds:
    """Cotas teóricas do Teorema 4.7 para um nó confluente de multiplicidade m."""

    alpha: float  # ||(A^0)^+||_2
    K: float  # m * 2^{m-1} * max(1, |z0|)^{m-1}
    delta_0: float  # (2 * alpha * sqrt((N - m) * m))^{-1}
    C: float  # 2 * m * K * sqrt(N - m) * (1 + |z0|)^m * alpha
    coeff_bound: float  # 2 * sqrt(N - m) * (1 + |z0|)^m * alpha * delta
    root_bound_asymptotic: float  # (C * delta)^{1/m}
    root_bound_general: float  # max(C * delta, (C * delta)^{1/m})
    condition_delta_le_delta0: bool
    condition_C_delta_le_1: bool


def exact_characteristic_coeffs(m: int, z0: complex = 1.0) -> np.ndarray:
    """
    Retorna os coeficientes s = [s_0, s_1, ..., s_{m-1}] do polinômio característico
    mônico (z - z0)^m = z^m + sum_{i=0}^{m-1} s_i z^i, com s_i = C(m, i) * (-z0)^{m-i}.
    """
    coeffs = np.array(
        [math.comb(m, i) * ((-z0) ** (m - i)) for i in range(m)],
        dtype=np.complex128 if np.iscomplexobj(z0) else np.float64,
    )
    return coeffs


def build_hankel_system(y: np.ndarray, m: int) -> tuple[np.ndarray, np.ndarray]:
    """
    Constrói a matriz de Hankel A (shape (N-m, m)) e o vetor b (shape (N-m,))
    conforme o Teorema 4.7:
        A_{n, i} = y_{n + i},   0 <= n < N - m,  0 <= i < m
        b_n      = y_{n + m},   0 <= n < N - m
    de modo que a recorrência exata satisfaz A s + b = 0.
    """
    y_arr = np.asarray(y)
    N = y_arr.shape[0]
    if N < 2 * m:
        raise ValueError(f"É necessário N >= 2m (recebido N={N}, m={m}).")

    rows = N - m
    A = np.empty((rows, m), dtype=y_arr.dtype)
    for i in range(m):
        A[:, i] = y_arr[i : i + rows]
    b = y_arr[m : m + rows].copy()
    return A, b


def hankel_amplification_alpha(y_exact: np.ndarray, m: int) -> float:
    """
    Calcula a constante de amplificação alpha = ||(A^0)^+||_2 = 1 / sigma_min(A^0).
    """
    A0, _ = build_hankel_system(y_exact, m)
    singular_values = np.linalg.svd(A0, compute_uv=False)
    sigma_min = float(singular_values[-1])
    if sigma_min <= 0.0:
        return float("inf")
    return 1.0 / sigma_min


def prony_ls_estimate(y: np.ndarray, m: int, h: float = 1.0) -> PronyResult:
    """
    Estimador de Prony por mínimos quadrados (Teorema 4.7):
        s' = argmin_s ||A' s + b'||_2
    e raízes r_1, ..., r_m de z^m + sum_{i=0}^{m-1} s'_i z^i = 0.
    """
    A_prime, b_prime = build_hankel_system(y, m)
    s_prime, _, _, _ = np.linalg.lstsq(A_prime, -b_prime, rcond=None)
    residual_norm = float(np.linalg.norm(A_prime @ s_prime + b_prime))

    # np.roots espera coeficientes do maior grau para o menor: [1, s'_{m-1}, ..., s'_0]
    poly_desc = np.concatenate(([1.0], s_prime[::-1]))
    roots = np.roots(poly_desc)
    exponents = np.log(roots.astype(np.complex128)) / h
    return PronyResult(
        coeffs=s_prime,
        roots=roots,
        exponents=exponents,
        residual_norm=residual_norm,
    )


def general_root_bound_from_coeff_error(
    coeff_error_norm: float, m: int, z0: complex = 1.0
) -> float:
    """
    Cota geral da demonstração do Teorema 4.7 (Passo 2, página 51 da dissertação):
        epsilon_* = K * ||s' - s||_2
        max_i |r_i - z0| <= max(m * epsilon_*, (m * epsilon_*)^{1/m})
    """
    K = m * (2 ** (m - 1)) * (max(1.0, abs(z0)) ** (m - 1))
    eps_star = K * coeff_error_norm
    m_eps = m * eps_star
    return float(max(m_eps, m_eps ** (1.0 / m)))


def theorem_4_7_bounds(
    y_exact: np.ndarray, m: int, delta: float, z0: complex = 1.0
) -> Theorem47Bounds:
    """
    Calcula todas as constantes e cotas superiores explícitas do Teorema 4.7.
    """
    N = len(y_exact)
    alpha = hankel_amplification_alpha(y_exact, m)
    K = float(m * (2 ** (m - 1)) * (max(1.0, abs(z0)) ** (m - 1)))
    delta_0 = 1.0 / (2.0 * alpha * math.sqrt((N - m) * m))
    coeff_factor = 2.0 * math.sqrt(N - m) * ((1.0 + abs(z0)) ** m) * alpha
    coeff_bound = coeff_factor * delta
    C = m * K * coeff_factor
    c_delta = C * delta
    root_asymptotic = c_delta ** (1.0 / m)
    root_general = max(c_delta, root_asymptotic)

    return Theorem47Bounds(
        alpha=alpha,
        K=K,
        delta_0=delta_0,
        C=C,
        coeff_bound=coeff_bound,
        root_bound_asymptotic=root_asymptotic,
        root_bound_general=root_general,
        condition_delta_le_delta0=(delta <= delta_0),
        condition_C_delta_le_1=(c_delta <= 1.0),
    )


def corollary_4_6_lower_bound(m: int, delta: float, a: float = 0.0) -> float:
    """
    Cota inferior minimax do Corolário 4.6:
        (1/2) * (4 * exp(-max(a, 0)) * delta)^{1/m}.
    """
    return 0.5 * ((4.0 * math.exp(-max(a, 0.0)) * delta) ** (1.0 / m))

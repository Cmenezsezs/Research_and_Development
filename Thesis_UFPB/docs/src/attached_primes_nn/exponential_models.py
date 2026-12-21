"""
Modelos de redes neurais rasas com ativação exponencial e aproximantes confluentes
(Seções 4.1, 4.4, 4.5 e 4.6.1 do Capítulo 4).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
import numpy as np


@dataclass
class ShallowExponentialNetwork:
    """
    Rede neural rasa com ativação exponencial (Seção 4.1):
        f(x) = sum_{j=1}^k c_j * exp(<w_j, x> + b_j) = sum_{j=1}^k gamma_j * exp(<w_j, x>)
    onde gamma_j = c_j * exp(b_j).
    """

    weights: np.ndarray  # shape (k,) para d=1 ou (k, d) para d>=1
    amplitudes: np.ndarray  # c_j, shape (k,)
    biases: np.ndarray | None = None  # b_j, shape (k,)

    def __post_init__(self) -> None:
        self.weights = np.asarray(self.weights, dtype=np.complex128)
        self.amplitudes = np.asarray(self.amplitudes, dtype=np.complex128)
        if self.biases is None:
            self.biases = np.zeros_like(self.amplitudes, dtype=np.complex128)
        else:
            self.biases = np.asarray(self.biases, dtype=np.complex128)

        if self.weights.ndim == 1:
            k = self.weights.shape[0]
        else:
            k = self.weights.shape[0]

        if self.amplitudes.shape != (k,) or self.biases.shape != (k,):
            raise ValueError("weights, amplitudes e biases devem ter o mesmo número de neurônios k.")

    @property
    def effective_coefficients(self) -> np.ndarray:
        """Retorna gamma_j = c_j * exp(b_j)."""
        return self.amplitudes * np.exp(self.biases)

    @property
    def num_neurons(self) -> int:
        return int(self.amplitudes.shape[0])

    def __call__(self, x: np.ndarray) -> np.ndarray:
        x_arr = np.asarray(x, dtype=np.complex128)
        gammas = self.effective_coefficients
        if self.weights.ndim == 1:
            # d = 1: x_arr shape (...)
            exponents = np.outer(x_arr.ravel(), self.weights)
            vals = np.exp(exponents) @ gammas
            return vals.reshape(x_arr.shape)
        # d > 1: x_arr shape (..., d)
        exponents = np.tensordot(x_arr, self.weights, axes=([-1], [-1]))
        return np.exp(exponents) @ gammas


def confluent_node_signal(x: np.ndarray, m: int, a: float = 0.0) -> np.ndarray:
    """
    Função confluente f_0(x) = x^{m-1} * exp(a*x) / (m-1)! (Teorema 4.5 e Seção 4.7).
    Corresponde a um nó de multiplicidade m no ponto a (Att(R f_0) = {m_a}).
    """
    if m < 1:
        raise ValueError("A multiplicidade m deve ser >= 1.")
    x_arr = np.asarray(x, dtype=np.float64)
    return (x_arr ** (m - 1)) * np.exp(a * x_arr) / math.factorial(m - 1)


def confluent_approximant(
    x: np.ndarray, m: int, eta: float, a: float = 0.0
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Constrói o aproximante de m neurônios do Teorema 4.5:
        f_eta(x) = (1 / (m * eta^{m-1})) * sum_{j=0}^{m-1} zeta^{-j(m-1)} * exp((a + eta*zeta^j)*x),
    onde zeta = exp(2*pi*i / m).

    Retorna:
        values: f_eta(x) (complex128; a parte imaginária é numericamente ~0)
        weights: pesos a + eta * zeta^j (shape (m,))
        coeffs: coeficientes gamma_j = zeta^{-j(m-1)} / (m * eta^{m-1}) (shape (m,))
    """
    if m < 2:
        raise ValueError("O Teorema 4.5 requer multiplicidade m >= 2.")
    if eta <= 0:
        raise ValueError("O parâmetro eta deve ser estritamente positivo.")

    j = np.arange(m, dtype=np.float64)
    zeta = np.exp(2j * np.pi / m)
    weights = a + eta * (zeta ** j)
    coeffs = (zeta ** (-j * (m - 1))) / (m * (eta ** (m - 1)))

    net = ShallowExponentialNetwork(weights=weights, amplitudes=coeffs)
    values = net(x)
    return values, weights, coeffs


def theorem_4_5_sup_bound(m: int, eta: float, a: float = 0.0) -> float:
    """
    Cota superior do Teorema 4.5 para sup_{x in [0,1]} |f_eta(x) - f_0(x)|:
        (1/4) * exp(max(a, 0)) * eta^m.
    """
    return 0.25 * math.exp(max(a, 0.0)) * (eta ** m)


def hausdorff_distance(set_a: np.ndarray, set_b: np.ndarray) -> float:
    """
    Distância de Hausdorff d_H(A, B) entre dois conjuntos finitos A, B em C.
    """
    a_arr = np.asarray(set_a, dtype=np.complex128).ravel()
    b_arr = np.asarray(set_b, dtype=np.complex128).ravel()
    if a_arr.size == 0 or b_arr.size == 0:
        raise ValueError("Os conjuntos A e B devem ser não vazios.")

    dist_matrix = np.abs(a_arr[:, None] - b_arr[None, :])
    d_ab = np.max(np.min(dist_matrix, axis=1))
    d_ba = np.max(np.min(dist_matrix, axis=0))
    return float(max(d_ab, d_ba))

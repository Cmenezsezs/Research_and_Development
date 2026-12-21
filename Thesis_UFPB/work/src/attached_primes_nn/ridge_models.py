"""
Modelos de redes neurais rasas com funções ridge suaves e aniquiladores direcionais
(Seção 4.8, Proposição 4.10 e Corolário 4.11 do Capítulo 4).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable
import numpy as np


def sigmoid(s: np.ndarray) -> np.ndarray:
    """Sigmoide logística clássica: 1 / (1 + exp(-s))."""
    return 1.0 / (1.0 + np.exp(-s))


def tanh_activation(s: np.ndarray) -> np.ndarray:
    """Tangente hiperbólica."""
    return np.tanh(s)


ACTIVATIONS: dict[str, Callable[[np.ndarray], np.ndarray]] = {
    "sigmoid": sigmoid,
    "tanh": tanh_activation,
}


@dataclass
class ShallowRidgeNetwork:
    """
    Soma de funções ridge suaves (Seção 4.8):
        f(x) = sum_{j=1}^n c_j * sigma(<w_j, x> + b_j)  em R^d, d >= 2.
    """

    weights: np.ndarray  # shape (n, d), vetores w_j dois a dois não proporcionais
    amplitudes: np.ndarray  # shape (n,)
    biases: np.ndarray  # shape (n,)
    activation: str = "sigmoid"

    def __post_init__(self) -> None:
        self.weights = np.asarray(self.weights, dtype=np.float64)
        self.amplitudes = np.asarray(self.amplitudes, dtype=np.float64)
        self.biases = np.asarray(self.biases, dtype=np.float64)
        if self.weights.ndim != 2 or self.weights.shape[1] < 2:
            raise ValueError("weights deve ter formato (n, d) com d >= 2.")
        if self.activation not in ACTIVATIONS:
            raise ValueError(f"Ativação não suportada: {self.activation}")
        self._sigma = ACTIVATIONS[self.activation]

    @property
    def unit_directions(self) -> np.ndarray:
        """Direções unitárias w_j / ||w_j||_2."""
        norms = np.linalg.norm(self.weights, axis=1, keepdims=True)
        return self.weights / norms

    def __call__(self, x: np.ndarray) -> np.ndarray:
        x_arr = np.asarray(x, dtype=np.float64)
        proj = x_arr @ self.weights.T + self.biases
        return self._sigma(proj) @ self.amplitudes

    def orthogonal_directions_2d(self) -> np.ndarray:
        """
        Para d = 2, retorna vetores unitários u_j ortogonais a w_j (<u_j, w_j> = 0),
        que geram os ideais primos P_{w_j} = (u_j · ∂) da Proposição 4.10.
        """
        if self.weights.shape[1] != 2:
            raise ValueError("orthogonal_directions_2d requer d = 2.")
        u = np.column_stack((-self.weights[:, 1], self.weights[:, 0]))
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        return u


def directional_derivative_fd(
    func: Callable[[np.ndarray], np.ndarray],
    x: np.ndarray,
    u: np.ndarray,
    eps: float = 1e-5,
) -> np.ndarray:
    """Derivada direcional (u · ∇) f(x) por diferenças finitas centradas de 2ª ordem."""
    u_vec = np.asarray(u, dtype=np.float64)
    return (func(x + eps * u_vec) - func(x - eps * u_vec)) / (2.0 * eps)


def composed_directional_annihilator_fd(
    func: Callable[[np.ndarray], np.ndarray],
    x: np.ndarray,
    directions_u: list[np.ndarray] | np.ndarray,
    eps: float = 1e-3,
) -> np.ndarray:
    """
    Aplica o operador diferencial composto D = prod_{j=1}^n (u_j · ∇) via diferenças
    finitas centradas recursivas. Pela Proposição 4.10, se <u_j, w_j> = 0 para cada j,
    então D pertence a P_{w_1} ∩ ... ∩ P_{w_n} = Ann_R(f) e portanto D f = 0.
    """
    dirs = [np.asarray(u, dtype=np.float64) for u in directions_u]

    def apply_rec(f_curr: Callable[[np.ndarray], np.ndarray], idx: int) -> Callable[[np.ndarray], np.ndarray]:
        if idx == len(dirs):
            return f_curr
        u = dirs[idx]

        def f_next(pts: np.ndarray) -> np.ndarray:
            return (f_curr(pts + eps * u) - f_curr(pts - eps * u)) / (2.0 * eps)

        return apply_rec(f_next, idx + 1)

    op = apply_rec(func, 0)
    return op(np.asarray(x, dtype=np.float64))


def estimate_ridge_directions_from_gradients(
    func: Callable[[np.ndarray], np.ndarray],
    x_samples: np.ndarray,
    n_angles: int = 360,
    eps: float = 1e-4,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Avalia a energia média da derivada direcional E(theta) = mean_x |(u(theta) · ∇) f(x)|^2
    para uma rede ridge em R^2, onde u(theta) = (-sin(theta), cos(theta)) é ortogonal à
    direção v(theta) = (cos(theta), sin(theta)).
    Para um único neurônio ridge g(<w, x>), E(theta) anula-se exatamente na direção de w.
    Para n neurônios, retorna o perfil angular (thetas, energies) para inspeção e validação.
    """
    x_arr = np.asarray(x_samples, dtype=np.float64)
    thetas = np.linspace(0.0, np.pi, n_angles, endpoint=False)
    energies = np.empty_like(thetas)
    for idx, th in enumerate(thetas):
        u = np.array([-np.sin(th), np.cos(th)])
        du = directional_derivative_fd(func, x_arr, u, eps=eps)
        energies[idx] = float(np.mean(du ** 2))
    return thetas, energies

"""
Suite de testes automatizados (unittest) para validação matemática e numérica
dos modelos do Capítulo 4.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np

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
    exact_characteristic_coeffs,
    general_root_bound_from_coeff_error,
    hankel_amplification_alpha,
    hausdorff_distance,
    prony_ls_estimate,
    theorem_4_5_sup_bound,
)


class TestChapter4Models(unittest.TestCase):
    def test_theorem_4_5_confluent_approximant_properties(self) -> None:
        x = np.linspace(0.0, 1.0, 501)
        for m in [2, 3, 4]:
            for eta in [0.05, 0.2, 0.8]:
                f0 = confluent_node_signal(x, m=m, a=0.3)
                f_eta, weights, _ = confluent_approximant(x, m=m, eta=eta, a=0.3)
                # f_eta deve ser real
                self.assertLess(np.max(np.abs(np.imag(f_eta))), 1e-10)
                # Distância de Hausdorff deve ser exatamente eta
                self.assertAlmostEqual(hausdorff_distance(np.array([0.3]), weights), eta, places=12)
                # Cota superior sup-norm do Teorema 4.5
                sup_err = float(np.max(np.abs(np.real(f_eta) - f0)))
                self.assertLessEqual(sup_err, theorem_4_5_sup_bound(m=m, eta=eta, a=0.3) * (1.0 + 1e-12))

    def test_section_4_5_exact_identifiability_noiseless(self) -> None:
        # Exemplo da Seção 4.5: f(x) = 3 e^x - 2 e^{2x}
        t = np.linspace(0.0, 1.0, 40)
        h = t[1] - t[0]
        net = ShallowExponentialNetwork(weights=np.array([1.0, 2.0]), amplitudes=np.array([3.0, -2.0]))
        y = np.real(net(t))
        res = prony_ls_estimate(y, m=2, h=h)
        self.assertLess(hausdorff_distance(res.exponents, np.array([1.0, 2.0])), 1e-11)

    def test_hankel_amplification_matches_thesis_table1(self) -> None:
        t = np.linspace(0.0, 1.0, 40)
        expected = {2: 17.9, 3: 1.9e3, 4: 2.2e5}
        for m, ref in expected.items():
            y0 = confluent_node_signal(t, m=m, a=0.0)
            alpha = hankel_amplification_alpha(y0, m=m)
            self.assertLess(abs(alpha - ref) / ref, 0.05)

    def test_theorem_4_7_general_root_bound_holds(self) -> None:
        rng = np.random.default_rng(99)
        t = np.linspace(0.0, 1.0, 40)
        h = t[1] - t[0]
        for m, delta in [(2, 1e-8), (3, 1e-8), (4, 1e-10)]:
            y0 = confluent_node_signal(t, m=m, a=0.0)
            s_exact = exact_characteristic_coeffs(m=m, z0=1.0)
            for _ in range(30):
                y_noisy = y0 + rng.uniform(-delta, delta, size=len(t))
                res = prony_ls_estimate(y_noisy, m=m, h=h)
                coeff_err = float(np.linalg.norm(res.coeffs - s_exact, ord=2))
                node_err = float(np.max(np.abs(res.roots - 1.0)))
                bound = general_root_bound_from_coeff_error(coeff_err, m=m, z0=1.0)
                self.assertLessEqual(node_err, bound * (1.0 + 1e-12))

    def test_proposition_4_10_ridge_annihilator(self) -> None:
        rng = np.random.default_rng(11)
        x = rng.uniform(-0.8, 0.8, size=(50, 2))
        for act in ["sigmoid", "tanh"]:
            net = ShallowRidgeNetwork(
                weights=np.array([[1.0, 0.3], [-0.4, 1.2]]),
                amplitudes=np.array([1.2, -0.9]),
                biases=np.array([0.1, -0.3]),
                activation=act,
            )
            u_orth = net.orthogonal_directions_2d()
            ann = composed_directional_annihilator_fd(net, x, u_orth, eps=1e-3)
            self.assertLess(float(np.sqrt(np.mean(ann ** 2))), 1e-6)


if __name__ == "__main__":
    unittest.main()

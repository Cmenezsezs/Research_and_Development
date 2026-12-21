"""
Modelos experimentais do Capítulo 4:
"Uma aplicação: redes neurais com ativação exponencial, estabilidade e primos anexados"
(Menezes, UFPB, 2016).
"""

from .exponential_models import (
    ShallowExponentialNetwork,
    confluent_node_signal,
    confluent_approximant,
    hausdorff_distance,
    theorem_4_5_sup_bound,
)
from .prony_estimator import (
    exact_characteristic_coeffs,
    build_hankel_system,
    hankel_amplification_alpha,
    prony_ls_estimate,
    theorem_4_7_bounds,
    corollary_4_6_lower_bound,
    general_root_bound_from_coeff_error,
)
from .ridge_models import (
    ShallowRidgeNetwork,
    directional_derivative_fd,
    composed_directional_annihilator_fd,
    estimate_ridge_directions_from_gradients,
)

__all__ = [
    "ShallowExponentialNetwork",
    "confluent_node_signal",
    "confluent_approximant",
    "hausdorff_distance",
    "theorem_4_5_sup_bound",
    "exact_characteristic_coeffs",
    "build_hankel_system",
    "hankel_amplification_alpha",
    "prony_ls_estimate",
    "theorem_4_7_bounds",
    "corollary_4_6_lower_bound",
    "general_root_bound_from_coeff_error",
    "ShallowRidgeNetwork",
    "directional_derivative_fd",
    "composed_directional_annihilator_fd",
    "estimate_ridge_directions_from_gradients",
]

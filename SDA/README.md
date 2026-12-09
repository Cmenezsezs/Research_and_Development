
# SOIR: Symbolic Interval Linear Regression

![Status](https://shields.io)
![Conference](https://shields.io)
![Topic](https://shields.io)

## Overview

This repository contains the Research & Development (R&D) implementation of **SOIR**, a novel linear regression model tailored for interval-valued symbolic variables. 

Introduced in an abstract published at the **IXth Workshop on Symbolic Data Analysis (SDA 2023)** in Paris, France, SOIR performs interval predictions using interval variables as regressors. By establishing a new paradigm in Symbolic Data Analysis (SDA), this model enables the reformulation and resolution of complex Data Science problems involving aggregated or uncertain data.

---

## Methodology & Benchmarks

To validate the efficiency of the proposed approach, SOIR was evaluated against well-established symbolic regression methods from the literature using a real-world dataset.

* **Dataset:** Real-world *Cholesterol-Age* dataset (Billard & Diday, 2006).
* **Evaluation Metric:** Mean Magnitude of Relative Error (MMRE), calculated according to Equation (5) in Souza (2016).
* **Benchmarked Methods:**
  * Center Method (**MC**)
  * Minimum and Maximum Method (**MinMax**)
  * Center and Range Method (**MCA**)
  * Constrained Center and Range Method (**MCAR**)
  * Complete Information Method (**MIC**)

### Key Results
SOIR outperformed all traditional literature benchmarks across the evaluated MMRE metrics, demonstrating higher accuracy and efficiency in interval prediction tasks.

---

## Getting Started

### Prerequisites
* [Ex: Python 3.9+ ou R 4.2+]
* [Ex: NumPy, Pandas, SciPy, Scikit-learn]

### Installation
1. Clone the repository:
   ```bash
   git clone https://github.com[seu-usuario]/[nome-do-repositorio].git
   cd [nome-do-repositorio]
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Usage
```python
# Exemplo de como rodar o modelo (substitua pelo seu código real)
from soir import SOIRModel

model = SOIRModel()
model.fit(X_train_intervals, y_train_intervals)
predictions = model.predict(X_test_intervals)
```

---

## References

* **Billard, L., & Diday, E. (2006).** *Symbolic Data Analysis: Conceptual Statistics and Data Mining*. John Wiley & Sons.
* **Souza, R. M. C. R. (2016).** A parametrized approach
for linear regression of interval data, Knowledge-Based Systems 131, 149-159.
* **Clemerson O. S. Menezes, Italo A. Carneiro, Lívia M. O. da Silva, Leandro C. Souza, Renata M. C. R. de Souza,** *SOIR: Self-organized Interval Regression*. IXth Workshop on Symbolic Data Analysis (SDA 2023), Paris, France. [https://sda2018.wixsite.com/sda2023paris]

---

## Author & Contact

* **[Clemerson O. S. Menezes]** - *Researcher / Machine Learning Scientist* - [www.linkedin.com/in/clemersonmenezes]

Feel free to reach out if you have any questions about the mathematical formulation, implementation, or potential collaborations!

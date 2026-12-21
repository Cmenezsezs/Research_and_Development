
# Sobre Primos Anexados de Módulos: Modelando de Redes Neurais Artificiais

[![Área](https://img.shields.io/badge/Área-Álgebra%20Comutativa-blue)]()
[![Aplicações](https://img.shields.io/badge/Aplicações-Redes%20Neurais%20e%20Modelos%20de%20Sinais-purple)]()

Repositório dedicado à dissertação **“Sobre ideais primos anexados de módulos”**, apresentada ao Programa de Pós-Graduação em Matemática da Universidade Federal da Paraíba (UFPB), em março de 2016, como requisito parcial para a obtenção do título de Mestre em Matemática.

O trabalho investiga a relação entre **representação secundária**, **ideais primos anexados**, **dualidade de Matlis**, **cohomologia local** e **co-localização**. Também desenvolve uma aplicação dessa estrutura algébrica à identificabilidade e à estabilidade de redes neurais rasas e modelos de sinais representados por somas de exponenciais e funções ridge suaves.

## Informações acadêmicas

- **Autor:** Clemerson Oliveira da Silva Menezes
- **Instituição:** Universidade Federal da Paraíba (UFPB)
- **Unidade:** Centro de Ciências Exatas e da Natureza
- **Programa:** Programa de Pós-Graduação em Matemática
- **Grau:** Mestrado em Matemática
- **Área de concentração:** Álgebra Comutativa
- **Orientador:** Prof. Dr. Roberto Callejas Bedregal
- **Coorientador:** Prof. Dr. Napoleón Caro Tuesta
- **Defesa:** 9 de março de 2016
- **Local:** João Pessoa – PB, Brasil

## Visão geral

A dissertação parte da teoria de representação secundária de módulos sobre anéis comutativos e estuda os ideais primos anexados que surgem dessas representações. A investigação explora como esses conceitos se relacionam com módulos de cohomologia local e com a dualidade de Matlis.

Sob hipóteses adequadas, são estabelecidas propriedades do dual de Matlis generalizado de módulos sobre anéis semilocais Noetherianos. Em particular, demonstra-se que esse dual é Artiniano e, portanto, representável, e obtém-se a igualdade entre seus ideais primos anexados e os ideais primos associados do módulo original.

O trabalho também descreve conjuntos de primos anexados de determinadas classes de módulos de cohomologia local e analisa a co-localização de módulos representáveis.

Por fim, a teoria é aplicada a modelos de redes neurais rasas e a sinais descritos por somas de exponenciais e funções ridge. Essa aplicação estabelece uma correspondência entre parâmetros dos modelos e invariantes algébricos, permitindo discutir identificabilidade e estabilidade na presença de ruído.

## Principais tópicos e resultados

### 1. Representação secundária e ideais primos anexados

- Definição e propriedades de módulos secundários e módulos `p`-secundários.
- Representação secundária de módulos como soma finita de submódulos secundários.
- Unicidade da representação secundária minimal.
- Demonstração de que módulos Artinianos admitem representação secundária.
- Representabilidade de módulos injetivos sobre anéis Noetherianos.
- Descrição dos ideais primos anexados a partir de uma representação secundária minimal.

### 2. Cohomologia local

- Resultados preliminares sobre módulos de cohomologia local.
- Condições sob as quais determinados módulos de cohomologia local são Artinianos.
- Teoremas clássicos de anulamento e não anulamento de Grothendieck.
- Teorema de não anulamento de Lichtenbaum–Hartshorne.

### 3. Primos anexados, cohomologia local e co-localização

- Descrição dos conjuntos de ideais primos anexados de determinadas classes de módulos de cohomologia local.
- Estudo dos módulos de cohomologia local com suporte em um ideal maximal.
- Análise dos primos anexados de módulos da forma \(H_{\mathfrak a}^{\dim R}(R)\).
- Relação entre primos associados e primos anexados via dualidade de Matlis.
- Estudo da co-localização de módulos representáveis sobre anéis locais completos.

Um dos resultados destacados é a descrição dos primos anexados do módulo de cohomologia local \(H_{\mathfrak a}^{\dim R}(R)\) em termos dos ideais primos que satisfazem a condição do teorema de não anulamento de Lichtenbaum–Hartshorne.

### 4. Aplicação a redes neurais e modelos de sinais

A aplicação considera redes neurais rasas *feedforward* e modelos de sinais representados por somas de exponenciais e funções ridge suaves.

#### Redes com ativação exponencial

Para modelos da forma

\[
f(x)=\sum_{j=1}^{k}\gamma_j e^{\langle w_j,x\rangle},
\]

a dissertação associa a função a um módulo cíclico de operadores diferenciais. Os ideais primos anexados desse módulo correspondem aos pesos dos neurônios — ou, em modelos de sinais, às frequências e aos polos.

A unicidade da representação secundária minimal fornece uma interpretação algébrica da identificabilidade dos parâmetros. O estudo também considera o caso confluente, no qual neurônios com pesos próximos se fundem.

#### Estabilidade no limite confluente

Em uma variável, é estabelecida uma análise quantitativa da recuperação dos pesos quando os neurônios se aproximam de uma configuração confluente. Para multiplicidade \(m\), obtém-se a taxa ótima de pior caso

\[
\delta^{1/m},
\]

sob as hipóteses específicas formuladas no trabalho: ordem conhecida, amostragem equiespaçada e ruído determinístico limitado. A análise inclui uma cota inferior minimax e uma cota superior para um estimador de Prony por mínimos quadrados.

#### Redes com ativações suaves não exponenciais

Para somas de funções ridge suaves, incluindo casos associados às ativações sigmoide logística e `tanh`, a dissertação utiliza resultados de cohomologia local para caracterizar algebricamente as direções dos neurônios por meio de primos associados e primos anexados de um módulo artiniano apropriado.

O texto delimita expressamente o alcance desses resultados: não apresenta uma garantia quantitativa de estabilidade para redes ridge, nem estende as conclusões a ativações não suaves como ReLU.

## Estrutura da dissertação

| Parte | Conteúdo |
|---|---|
| Introdução | Motivação, objetivos e organização do trabalho |
| Capítulo 1 | Representação secundária de módulos sobre um anel comutativo |
| Capítulo 2 | Cohomologia local |
| Capítulo 3 | Ideais primos anexados, módulos de cohomologia local e co-localização |
| Capítulo 4 | Aplicação a redes neurais com ativação exponencial, estabilidade e primos anexados |
| Apêndice A | Completamento |
| Apêndice B | Módulos injetivos |

## Contribuições e delimitações

O trabalho articula resultados de Álgebra Comutativa com problemas de Ciência de Dados e Inteligência Artificial. No capítulo aplicado, a dissertação distingue a tradução de resultados algébricos já conhecidos para a linguagem de representação secundária e primos anexados dos resultados quantitativos desenvolvidos para o regime confluente.

Em particular:

- A identificação dos pesos de redes exponenciais por primos anexados organiza, em linguagem algébrica, propriedades clássicas de decomposição e identificabilidade.
- A análise de estabilidade em uma variável fornece cotas explícitas e estabelece a ordem ótima \(\delta^{1/m}\) no cenário considerado.
- Para redes ridge suaves, a contribuição apresentada é estrutural: as direções dos neurônios são descritas por invariantes algébricos associados ao módulo e à sua cohomologia local.

A dissertação também registra problemas em aberto, incluindo extensões para várias variáveis, estabilidade no nível dos ideais, controle das constantes, amplitudes limitadas, ordem desconhecida, ruído aleatório e estabilidade para redes ridge.

## Palavras-chave

Álgebra comutativa; representação secundária; ideais primos anexados; dualidade de Matlis; co-localização; cohomologia local; redes neurais; identificabilidade; estabilidade; método de Prony.

## Mapeamento Teoria → Código

| Seção / Resultado no Capítulo 4 | Conceito | Implementação |
| :--- | :--- | :--- |
| **Seções 4.1, 4.4 e 4.5** | Redes neurais exponenciais rasas $f(x)=\sum_j c_j e^{\langle w_j,x\rangle+b_j}$, polinômios-exponenciais e identificabilidade (Teorema 4.2) | `src/attached_primes_nn/exponential_models.py` |
| **Seção 4.6.1 (Teorema 4.5 e Corolário 4.6)** | Aproximantes confluentes $f_\eta$ de $m$ neurônios, distância de Hausdorff $d_H=\eta$ e cota inferior minimax $\frac{1}{2}(4e^{-\max(a,0)}\delta)^{1/m}$ | `src/attached_primes_nn/exponential_models.py`, `prony_estimator.py` |
| **Seção 4.6.2 (Teorema 4.7 e Corolário 4.8)** | Estimador de Prony por mínimos quadrados, matriz de Hankel $A^0$, amplificação $\alpha=\|(A^0)^+\|_2$ e cota superior $(C\delta)^{1/m}$ | `src/attached_primes_nn/prony_estimator.py` |
| **Seção 4.7 (Ilustração numérica)** | Protocolo $N=40$, $h=1/39$, ruído uniforme em $[-\delta,\delta]$, 300 sorteios, Tabela 1 e inclinações log–log $1/m$ | `benchmarks/run_benchmark.py`, `benchmarks/generate_plots.py` |
| **Seção 4.8 (Proposição 4.10 e Corolário 4.11)** | Redes *ridge* suaves em $\mathbb{R}^d$ (`sigmoid` e `tanh`) e aniquilação por operadores direcionais $P_w$ | `src/attached_primes_nn/ridge_models.py` |

## Como Executar

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Rodar o benchmark completo (gera data/ e results/*.csv, *.json)
python3 benchmarks/run_benchmark.py

# 3. Gerar os gráficos de validação (results/figures/*.png)
python3 benchmarks/generate_plots.py

# 4. Executar a suíte de testes unitários
python3 -m unittest discover -s tests -v
```

## Resumo dos Resultados do Benchmark

### 1. Reprodução da Tabela 1 (Seção 4.7, $N=40$, 300 sorteios, seed 42)

Amplificação da matriz de Hankel $\alpha = \|(A^0)^+\|_2$:
- $m=2$: `17.90` (dissertação: `17.9`)
- $m=3$: `1.94e3` (dissertação: `1.9e3`)
- $m=4$: `2.17e5` (dissertação: `2.2e5`)

| $m$ | $\delta$ | $\max \|s' - s\|_2$ (obs.) | $\max \|s' - s\|_2$ (tese) | $\max_i |r_i - 1|$ (obs.) | $\max_i |r_i - 1|$ (tese) | Cota Teorema 4.7 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2 | $10^{-10}$ | $1.24 \times 10^{-9}$ | $1.6 \times 10^{-9}$ | $6.72 \times 10^{-6}$ | $7.6 \times 10^{-6}$ | PASS |
| 2 | $10^{-6}$ | $1.53 \times 10^{-5}$ | $1.4 \times 10^{-5}$ | $7.60 \times 10^{-4}$ | $7.0 \times 10^{-4}$ | PASS |
| 3 | $10^{-10}$ | $3.81 \times 10^{-7}$ | $4.4 \times 10^{-7}$ | $1.02 \times 10^{-3}$ | $1.0 \times 10^{-3}$ | PASS |
| 3 | $10^{-6}$ | $3.99 \times 10^{-3}$ | $4.3 \times 10^{-3}$ | $2.41 \times 10^{-2}$ | $2.7 \times 10^{-2}$ | PASS |
| 4 | $10^{-12}$ | $9.24 \times 10^{-7}$ | $1.0 \times 10^{-6}$ | $4.22 \times 10^{-3}$ | $4.4 \times 10^{-3}$ | PASS |
| 4 | $10^{-8}$ | $1.16 \times 10^{-2}$ | $9.7 \times 10^{-3}$ | $5.31 \times 10^{-2}$ | $5.1 \times 10^{-2}$ | PASS |

### 2. Inclinações Log–Log (4 décadas de $\delta$)

| Multiplicidade $m$ | Teórica ($1/m$) | Dissertação | Observada (nós) | Observada (Vieta $\|s'-s\|_2$) |
| :---: | :---: | :---: | :---: | :---: |
| 2 | 0.500 | 0.499 | 0.508 | 1.014 |
| 3 | 0.333 | 0.345 | 0.343 | 1.003 |
| 4 | 0.250 | 0.258 | 0.271 | 1.010 |

### 3. Outras Validações
- **Teorema 4.5 (aproximantes confluentes $f_\eta$):** em 100% dos 36 cenários testados ($m\in\{2,3,4\}$, $a\in\{0,0.5\}$, $\eta\in[0.02,1]$), $f_\eta$ é real, $d_H(\{a\}, W(f_\eta)) = \eta$ e $\sup_{x\in[0,1]} |f_\eta(x)-f_0(x)| \le \frac{1}{4}e^{\max(a,0)}\eta^m$.
- **Teorema 4.2 (nós separados vs. confluentes):** para $f(x) = 3e^x - 2e^{2x}$, a recuperação sem ruído tem erro $< 10^{-11}$ e, sob ruído, apresenta taxa linear $O(\delta)$ (inclinação log–log $\approx 1.00$).
- **Seção 4.8 (redes *ridge* suaves):** para `sigmoid` e `tanh` ($n=1,2,3$ em $\mathbb{R}^2$), o operador composto $\prod_j (u_j\cdot\nabla)$ com $\langle u_j, w_j\rangle=0$ suprime o sinal com razão RMS $\le 2.5 \times 10^{-8}$ em relação ao controle não ortogonal.

## Referência bibliográfica

> MENEZES, Clemerson Oliveira da Silva. **Sobre ideais primos anexados de módulos**. 2016. Dissertação (Mestrado em Matemática) — Centro de Ciências Exatas e da Natureza, Universidade Federal da Paraíba, João Pessoa, 2016.

## Arquivo da dissertação

Se o PDF estiver incluído neste repositório, ele poderá ser disponibilizado, por exemplo, em `Thesis_UFPB.pdf`. Ajuste o caminho abaixo caso o nome ou a localização do arquivo seja diferente:

[Consultar a dissertação](Thesis_UFPB.pdf)

---

**Nota:** Este README apresenta o escopo e os resultados descritos na dissertação. Ele não afirma a existência de uma implementação computacional ou de experimentos reproduzíveis em código neste repositório.

# Forecast Calibration Report

_Generated 2026-12-13_

Total: 30  ·  resolved: 24  ·  needs_review/void: 1  ·  void rate: 3%

### Overall

- N: **24**  ·  base rate: 0.50
- Brier: **0.3456**  ·  log loss: 0.9113
- REL (lower better): 0.1331  ·  RES (higher better): 0.0375  ·  UNC: 0.2500
- BSS vs base rate: **-0.382** — no skill over the base rate ❌

> ⚠️ N=24 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.2–0.3 | 5 | 0.28 | 0.80 |
| 0.4–0.5 | 2 | 0.42 | 0.50 |
| 0.5–0.6 | 12 | 0.55 | 0.50 |
| 0.8–0.9 | 5 | 0.80 | 0.20 |

## By dimension

### momentum.rel_strength

- N: **14**  ·  base rate: 0.50
- Brier: **0.4121**  ·  log loss: 1.0636
- REL (lower better): 0.2264  ·  RES (higher better): 0.0643  ·  UNC: 0.2500
- BSS vs base rate: **-0.649** — no skill over the base rate ❌

> ⚠️ N=14 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.2–0.3 | 5 | 0.28 | 0.80 |
| 0.4–0.5 | 2 | 0.42 | 0.50 |
| 0.5–0.6 | 2 | 0.55 | 0.50 |
| 0.8–0.9 | 5 | 0.80 | 0.20 |

### signal.capitulation

- N: **10**  ·  base rate: 0.50
- Brier: **0.2525**  ·  log loss: 0.6982
- REL (lower better): 0.0025  ·  RES (higher better): 0.0000  ·  UNC: 0.2500
- BSS vs base rate: **-0.010** — no skill over the base rate ❌

> ⚠️ N=10 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.5–0.6 | 10 | 0.55 | 0.50 |

## By layer

### Layer 01

- N: **1**  ·  base rate: 1.00
- Brier: **0.2025**  ·  log loss: 0.5978
- REL (lower better): 0.2025  ·  RES (higher better): 0.0000  ·  UNC: 0.0000
- BSS: undefined (one-sided outcomes)

> ⚠️ N=1 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.5–0.6 | 1 | 0.55 | 1.00 |

### Layer 03

- N: **2**  ·  base rate: 1.00
- Brier: **0.1212**  ·  log loss: 0.4105
- REL (lower better): 0.1212  ·  RES (higher better): 0.0000  ·  UNC: 0.0000
- BSS: undefined (one-sided outcomes)

> ⚠️ N=2 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.5–0.6 | 1 | 0.55 | 1.00 |
| 0.8–0.9 | 1 | 0.80 | 1.00 |

### Layer 05

- N: **1**  ·  base rate: 1.00
- Brier: **0.5184**  ·  log loss: 1.2730
- REL (lower better): 0.5184  ·  RES (higher better): 0.0000  ·  UNC: 0.0000
- BSS: undefined (one-sided outcomes)

> ⚠️ N=1 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.2–0.3 | 1 | 0.28 | 1.00 |

### Layer 06

- N: **5**  ·  base rate: 0.20
- Brier: **0.4359**  ·  log loss: 1.1238
- REL (lower better): 0.3359  ·  RES (higher better): 0.0600  ·  UNC: 0.1600
- BSS vs base rate: **-1.724** — no skill over the base rate ❌

> ⚠️ N=5 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.2–0.3 | 2 | 0.28 | 0.50 |
| 0.5–0.6 | 1 | 0.55 | 0.00 |
| 0.8–0.9 | 2 | 0.80 | 0.00 |

### Layer 07

- N: **2**  ·  base rate: 0.50
- Brier: **0.4882**  ·  log loss: 1.2385
- REL (lower better): 0.4882  ·  RES (higher better): 0.2500  ·  UNC: 0.2500
- BSS vs base rate: **-0.953** — no skill over the base rate ❌

> ⚠️ N=2 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.4–0.5 | 1 | 0.42 | 1.00 |
| 0.8–0.9 | 1 | 0.80 | 0.00 |

### Layer 08

- N: **1**  ·  base rate: 0.00
- Brier: **0.6400**  ·  log loss: 1.6094
- REL (lower better): 0.6400  ·  RES (higher better): 0.0000  ·  UNC: 0.0000
- BSS: undefined (one-sided outcomes)

> ⚠️ N=1 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.8–0.9 | 1 | 0.80 | 0.00 |

### Layer 09

- N: **4**  ·  base rate: 1.00
- Brier: **0.3604**  ·  log loss: 0.9354
- REL (lower better): 0.3604  ·  RES (higher better): 0.0000  ·  UNC: 0.0000
- BSS: undefined (one-sided outcomes)

> ⚠️ N=4 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.2–0.3 | 2 | 0.28 | 1.00 |
| 0.5–0.6 | 2 | 0.55 | 1.00 |

### Layer 10

- N: **3**  ·  base rate: 0.00
- Brier: **0.2605**  ·  log loss: 0.7139
- REL (lower better): 0.2605  ·  RES (higher better): 0.0000  ·  UNC: 0.0000
- BSS: undefined (one-sided outcomes)

> ⚠️ N=3 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.4–0.5 | 1 | 0.42 | 0.00 |
| 0.5–0.6 | 2 | 0.55 | 0.00 |

### Layer 11

- N: **5**  ·  base rate: 0.40
- Brier: **0.2625**  ·  log loss: 0.7182
- REL (lower better): 0.0225  ·  RES (higher better): 0.0000  ·  UNC: 0.2400
- BSS vs base rate: **-0.094** — no skill over the base rate ❌

> ⚠️ N=5 < 30: the decomposition is noise — do not over-interpret.

| bin | n | p̄ | ō |
|---|---|---|---|
| 0.5–0.6 | 5 | 0.55 | 0.40 |


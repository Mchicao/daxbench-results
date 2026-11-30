# DAXBench Results

[English](#english) · [Español](#español) · [Published Results / Resultados publicados](#published-results--resultados-publicados) · [Interactive Dashboard](https://matiaschicao.cl/daxbench/index.html)

---

## English

**DAXBench** is an execution-based benchmark that measures how reliably language models write **DAX** (the formula and query language used in Power BI) against a real semantic model.

The interactive charts (accuracy vs. cost, latency, tokens, and Pareto frontier) are published on the [DAXBench public dashboard](https://matiaschicao.cl/daxbench/index.html).

### What this benchmark set out to test

Most LLM coding benchmarks focus on Python, JavaScript, or SQL. In real Business Intelligence work, however, writing DAX that merely *looks* plausible is not enough: subtle mistakes in filter context, table relationships, `BLANK` vs. `0` handling, or column aggregation silently return wrong numbers.

DAXBench was built to answer four practical questions:

1. **Real Power BI accuracy, not syntax guessing:** Do generated DAX measures and table queries actually execute and return the exact expected values inside Power BI across different filter contexts?
2. **Local vs. cloud models:** How close can small, quantized local models running on consumer hardware (`llama.cpp`) get to frontier cloud APIs on real BI tasks?
3. **Cost, speed, and reasoning tradeoffs:** How much accuracy do extra thinking levels, token budgets, speculative decoding (MTP), or larger models add—and at what cost and latency?
4. **One-shot vs. realistic retries:** Does letting a model retry using only real Power BI execution errors (`syntax-agentic`, without revealing reference DAX or expected values) improve results over a single attempt?

### Why there are two suites (41 tasks → 71 tasks)

- **41-task suite (scalar measures):** The original suite evaluated 41 scalar DAX measures across 12 local and cloud configurations. Once Gemma 4 12B QAT reached `41/41` (`100.00%`), this suite hit its ceiling and stopped separating stronger models.
- **71-task suite (expanded mixed suite):** Adds 30 harder tasks (56 scalar + 15 table queries) evaluated across multiple filter contexts, covering groupings, composite keys, rankings, tie-breaking, weighted ratios, cumulative calculations, and empty/`BLANK` behavior. The public dashboard snapshot (`15 Oct 2026`) publishes **14 completed runs** on this expanded suite with accuracy, estimated API cost, generation time, and token usage.

### How a run works

1. **Generate:** Provide the model with the task and semantic model context needed to write DAX (never the reference formula). In `syntax-agentic` runs, the model can revise its expression using raw Power BI error feedback.
2. **Execute in Power BI:** Run both the generated DAX and the reference DAX directly against the Power BI engine across the configured filter contexts.
3. **Compare results:** Verify exact scalar values (`1×1`, distinguishing `BLANK` from `0`, numeric tolerance `0.01`) or full tables (shape, normalized DAX column names via `dax_name_casefold_v1`, row-level value association, and duplicate preservation).
4. **Score:** Divide passed tasks by total evaluated tasks.

### Important comparability notes

- **Scoring versions on the 71-task suite:** Three runs use **corrected** scoring (`dax_name_casefold_v1`, which treats equivalent DAX column headers such as `Col`, `[Col]`, and `Table[Col]` as the same column while still rejecting wrong values, extra columns, or ambiguous names). Eleven earlier runs use **legacy** scoring and have not been reevaluated yet, so they may contain false negatives and are not strictly like-for-like with corrected runs.
- **Different harnesses and categories:** Results span direct shared-context API runs (`Google API · shared context`, `Z.AI API · shared context`), restricted one-shot CLI runs (`OpenCode`), native CLI harnesses (`Codex`, `Antigravity`), and local `llama-server` setups. Compare within the same category/setup before drawing direct rankings.
- **Estimated API costs:** Cost figures on the 71-task dashboard are standard API equivalents or usage-based calculations, not provider invoices. `≥` indicates a partial minimum that excludes unlogged cache costs; `≈` indicates an API-equivalent estimate without cache discounts.
- **Scope and privacy:** Scores reflect these recorded setups on this private suite and do not guarantee identical performance on other datasets. The underlying Power BI model, schema, tasks, and reference DAX are held privately.

---

## Español

**DAXBench** es un benchmark basado en ejecución real que mide con qué frecuencia los modelos de lenguaje generan expresiones **DAX** correctas (el lenguaje de fórmulas y consultas de Power BI) sobre un modelo semántico real.

Los gráficos interactivos (precisión vs. costo, tiempo, tokens y frontera de Pareto) están publicados en el [dashboard público de DAXBench](https://matiaschicao.cl/daxbench/index.html).

### Qué buscaba medir con este benchmark

La mayoría de los benchmarks de programación para LLMs evalúan Python, JavaScript o SQL. En trabajo real de Business Intelligence, que una fórmula DAX *parezca* correcta no basta: pequeños errores en contexto de filtro, relaciones entre tablas, manejo de `BLANK` frente a `0` o granularidad producen números incorrectos de forma silenciosa.

Este benchmark se construyó para responder cuatro preguntas concretas:

1. **Precisión real en Power BI, no similitud textual:** ¿Las medidas y consultas DAX generadas ejecutan correctamente y devuelven los valores exactos esperados dentro de Power BI bajo distintos contextos de filtro?
2. **Modelos locales vs. modelos en la nube:** ¿Qué tan cerca pueden llegar modelos locales pequeños y cuantizados en hardware de consumo (`llama.cpp`) frente a modelos cloud en tareas reales de BI?
3. **Relación entre precisión, costo, latencia y razonamiento:** ¿Cuánta precisión aporta subir el nivel de razonamiento (*thinking*), consumir más tokens, usar decodificación especulativa (MTP) o elegir un modelo más grande, y a qué costo en tiempo y dinero?
4. **One-shot vs. reintentos realistas:** ¿Mejora el resultado cuando el modelo puede corregir su respuesta viendo únicamente errores reales de ejecución de Power BI (`syntax-agentic`), sin revelar nunca el DAX de referencia ni el resultado esperado?

### Por qué existen dos suites (41 tareas → 71 tareas)

- **Suite de 41 tareas (medidas escalares):** La suite inicial evaluó 41 medidas DAX escalares en 12 configuraciones locales y en la nube. Cuando Gemma 4 12B QAT alcanzó `41/41` (`100.00%`), la suite tocó techo y dejó de dar margen para diferenciar modelos más capaces.
- **Suite de 71 tareas (suite ampliada mixta):** Añade 30 tareas más exigentes (56 escalares + 15 consultas tabulares) evaluadas en múltiples contextos de filtro, incluyendo agrupaciones, claves compuestas, rankings, desempates, ratios ponderados, acumulados y comportamiento ante ausencia de datos (`BLANK`). El corte público del dashboard (`15 Oct 2026`) publica **14 corridas completas** en esta suite con precisión, costo equivalente API, tiempo de generación y consumo de tokens.

### Cómo funciona una corrida

1. **Generación:** Se entrega al modelo la tarea y el contexto del modelo semántico necesarios para escribir DAX (nunca la fórmula de referencia). En modo `syntax-agentic`, el modelo puede reintentar usando únicamente los mensajes de error reales de Power BI.
2. **Ejecución en Power BI:** Se ejecutan tanto el DAX generado como el DAX de referencia directamente contra el motor de Power BI en los contextos de filtro definidos.
3. **Comparación de resultados:** Se verifican valores escalares exactos (`1×1`, distinguiendo `BLANK` de `0`, con tolerancia numérica de `0.01`) o tablas completas (dimensiones, nombres de columna DAX normalizados mediante `dax_name_casefold_v1`, asociación de valores por fila y preservación de duplicados).
4. **Puntaje:** Se divide la cantidad de tareas aprobadas entre el total de tareas evaluadas.

### Notas importantes sobre comparabilidad

- **Versiones de scoring en la suite de 71 tareas:** Tres corridas utilizan el scoring **corregido** (`dax_name_casefold_v1`, que acepta nombres de columna DAX equivalentes como `Col`, `[Col]` y `Table[Col]` sin dejar de rechazar valores incorrectos, columnas extra o encabezados ambiguos). Once corridas anteriores conservan el scoring **legacy** y aún no se han reevaluado, por lo que pueden incluir falsos negativos y no son estrictamente comparables uno a uno con las corridas corregidas.
- **Diferentes harnesses y categorías:** Las corridas abarcan llamadas directas a API con contexto compartido (`Google API · shared context`, `Z.AI API · shared context`), ejecuciones restringidas one-shot (`OpenCode`), harnesses CLI nativos (`Codex`, `Antigravity`) y servidores locales (`llama-server`). Conviene comparar dentro de la misma categoría antes de sacar conclusiones directas.
- **Costos API estimados:** Los montos en USD del dashboard de 71 tareas son equivalentes de tarifa API estándar o cálculos a partir de tokens reportados, no facturas reales del proveedor. `≥` indica un mínimo parcial que excluye costos de caché no registrados; `≈` indica una estimación equivalente sin descuento por caché.
- **Alcance y privacidad:** Los puntajes reflejan el rendimiento de estas configuraciones sobre esta suite privada y no garantizan el mismo desempeño en otros modelos de datos. El archivo PBIX, el esquema, las preguntas y el DAX de referencia se mantienen privados.

---

## Published Results / Resultados publicados

Interactive charts & filters / Gráficos interactivos y filtros: **https://matiaschicao.cl/daxbench/index.html**

### 71-task suite (Public snapshot: 15 Oct 2026 · 14 completed runs)

#### Corrected scoring (`dax_name_casefold_v1`) · Shared-context API

| Model / Level | Harness | Correct | Accuracy | Total Cost (USD) | Cost / Task | Generation Time | Total Tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gemini 4 Argon · low | Google API · shared context | 71/71 | 100.0% | $0.47 | $0.0066 | 14.2 min | 726k |
| Gemini 4 Argon · medium | Google API · shared context | 71/71 | 100.0% | $0.49 | $0.0068 | 24.9 min | 725k |
| GLM 5.3 · low | Z.AI API · shared context | 58/71 | 81.7% | ≈ $0.22 | ≈ $0.0032 | 4.4 min | 674k |

#### Legacy scoring (not yet reevaluated with corrected column-name comparison)

| Model / Level | Harness | Correct | Accuracy | Total Cost (USD) | Cost / Task | Generation Time | Total Tokens |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-6 Luna · max | Codex | 67/71 | 94.4% | ≈ $0.15 | ≈ $0.0021 | 13.4 min | 1.4M |
| Gemini 3.8 Flash · high | Antigravity | 67/71 | 94.4% | ≥ $3.62 | ≥ $0.051 | 92.9 min | 1.9M |
| Gemini 3.8 Flash · medium | Antigravity | 66/71 | 93.0% | ≥ $1.39 | ≥ $0.02 | 23.2 min | 1.3M |
| GPT-6 Luna · high | Codex | 65/71 | 91.5% | ≈ $0.14 | ≈ $0.002 | 10.3 min | 1.3M |
| GPT-6 Luna · xhigh | Codex | 65/71 | 91.5% | ≈ $0.15 | ≈ $0.0021 | 13.2 min | 1.4M |
| GPT-6.1 Sol · low | Codex | 65/71 | 91.5% | ≈ $2.81 | ≈ $0.04 | 11.2 min | 1.4M |
| GLM 5.3 Flash · high | OpenCode (one-shot) | 63/71 | 88.7% | ≈ $0.071 | ≈ $0.001 | 30.9 min | 355k |
| GPT-6 Luna · medium | Codex | 62/71 | 87.3% | ≈ $0.13 | ≈ $0.0019 | 5.7 min | 1.3M |
| GPT-6 Luna · low | Codex | 61/71 | 85.9% | ≈ $0.13 | ≈ $0.0019 | 5.3 min | 1.3M |
| Gemini 3.8 Flash · low | Antigravity | 58/71 | 81.7% | ≥ $0.88 | ≥ $0.012 | 7.9 min | 1.1M |
| GLM 5.3 Flash · low · repeat | OpenCode (one-shot) | 55/71 | 77.5% | ≈ $0.051 | ≈ $0.00072 | 18.6 min | 314k |

> **Cost legend / Leyenda de costos:** `$` = calculated from reported API usage (not an invoice) · `≈` = API-equivalent estimate without cache discount · `≥` = partial minimum excluding unlogged cache cost.

### 41-task suite (Initial scalar suite · 12 configurations)

Also available as CSV in [`results/leaderboard.csv`](results/leaderboard.csv) and on the **41-task accuracy** tab of the [public dashboard](https://matiaschicao.cl/daxbench/index.html).

| Model Configuration | Execution Mode | Correct | Accuracy |
| --- | --- | ---: | ---: |
| Gemma 4 12B QAT + MTP | `llama-server + MTP, 5 workers` | 41/41 | 100.00% |
| Gemma 4 12B QAT | `llama-server, 5 workers` | 41/41 | 100.00% |
| Gemma 4 12B QAT (syntax-agentic) | `llama-server + syntax-agentic, 5 workers` | 41/41 | 100.00% |
| GLM-5.2 (clean) | `raw Z.AI coding endpoint, 2 workers` | 40/41 | 97.56% |
| Qwen3.6 35B A3B (syntax-agentic) | `llama-server + syntax-agentic, 5 workers` | 40/41 | 97.56% |
| Qwen3.6 35B A3B IQ4_XS | `llama-server, 5 workers` | 39/41 | 95.12% |
| GLM-5.2 (opencode) | `opencode CLI, 5 workers` | 39/41 | 95.12% |
| Gemma 4 E4B QAT (thinking) | `llama-server + thinking, 5 workers` | 36/41 | 87.80% |
| Gemma 4 E4B (historical) | `llama-server, 5 workers` | 35/41 | 85.37% |
| Gemma 4 E4B QAT (no-thinking) | `llama-server, 5 workers` | 32/41 | 78.05% |
| Gemma 4 E4B (non-QAT) | `llama-server, 5 workers` | 31/41 | 75.61% |
| Gemma 4 E4B QAT (syntax-agentic) | `llama-server + syntax-agentic, 5 workers` | 30/41 | 73.17% |

---

## Repository Contents / Contenido del repositorio

- [`results/leaderboard.csv`](results/leaderboard.csv) — Aggregate pass counts and accuracy for the 12 recorded 41-task configurations. / Resumen en CSV con aciertos y precisión de las 12 configuraciones de la suite de 41 tareas.
- [`scoring/comparison.py`](scoring/comparison.py) — Reusable DAX execution and scalar/table comparison logic (`dax_name_casefold_v1`). To apply this method to your own tasks, supply your own Power BI model, prompts, reference DAX, and a connector that executes DAX queries. / Lógica reutilizable de ejecución y comparación de escalares y tablas (`dax_name_casefold_v1`) para evaluar tus propias tareas sobre tu modelo de Power BI.
- [Interactive public dashboard](https://matiaschicao.cl/daxbench/index.html) — Static snapshot (`15 Oct 2026`) with interactive accuracy vs. cost, latency, token charts, Pareto frontier, and both campaign tables. / Corte estático con gráficos interactivos de precisión, costo, latencia, tokens, frontera de Pareto y tablas de ambas campañas.

# Quantum Quantitative Models: Constraint Violation and Projection Repair in Hybrid Quantum-Classical Forecasting

## Identity coherence, calibration, and finite-shot sampling cost in simulated quantum forecasters

Saurabh Kohli, Senior Member, IEEE  
Independent Researcher, Livingston, New Jersey, USA  
ORCID: 0009-0002-0106-5730  
Corresponding author: iSaurabhKohli@gmail.com

**Manuscript status:** Draft prepared 2026-12-16; pre-registered primary and Chronos secondary results wording approved by the author and applied 2026-12-19. Approved placeholder fills applied 2026-12-19; funding and competing-interests declarations confirmed by the author and delete-or-disclose wording for never-run analyses applied 2026-12-20; final generator, simulator, reference, and declaration fills applied 2026-12-20; only the public repository/archived DOI insertion remains before submission. This draft has not been submitted or published.

## Abstract

Quantum forecasting studies usually evaluate whether a quantum or hybrid quantum-classical model predicts a series accurately. Quantitative forecasting imposes an additional requirement: the emitted values must jointly satisfy hard constraints, including non-negativity, known bounds, monotonicity where the quantity is cumulative, parts summing to a total, and ordered predictive quantiles. This paper uses the proposed label Quantum Quantitative Models (QQM) for hybrid quantum-classical forecasters that emit such constrained quantitative forecast vectors. The label is defined operationally for this study; it is not treated as an established model class. We propose a pre-registered audit in which raw, pre-repair hard-constraint violation is the primary endpoint across classical, time-series foundation-model, and simulated quantum or hybrid forecasters evaluated on identical hierarchical and bounded tasks. Secondary endpoints measure accuracy and calibration before and after a deterministic projection gate, violation-triggered abstention, encoding and finite-shot sampling cost, and training failure. The design tests whether encoding quantisation, expectation-value readout, reservoir memory, or finite-shot sampling creates characteristic violation modes, and whether repairing those violations removes any apparent accuracy or calibration benefit. The audit evaluated classical, reservoir, and simulated quantum forecasters on identical hierarchical tasks (five synthetic seeds, Labour, and Census BPS; horizons 1, 3, 6, and 12; 2,880 paired forecast vectors per primary contrast). First, exact-simulation quantum forecasts violated hard constraints more than independent ridge forecasts on average (mean paired difference 0.0731, 95% CI [0.0275, 0.1407], Holm p = 0.0006), but the median paired difference was 0.0012, and the mean was dominated by a heavy BPS tail. Second, the quantum arm did not differ significantly from a classical reservoir (mean difference 0.0347, 95% CI [-0.0130, 0.1010], Holm p = 0.202; median -0.0009), so no characteristic quantum violation mode is established against a memory-matched classical control. Third, 64 shared shots did not increase violation relative to exact simulation (mean difference -0.0222, 95% CI [-0.0595, -0.0012], Holm p = 0.030; median 0.0002). Overall, violation magnitude, not violation rate, discriminated between independent per-node arms, and pooled means must be read with medians and per-dataset effects. The contribution is a violation-first evaluation protocol for quantum quantitative forecasting, not a claim of quantum advantage.

**Keywords:** Quantum Quantitative Models; quantum machine learning; forecasting; hierarchical reconciliation; constraint violation; projection; calibration; finite-shot sampling

## 1. Introduction

Quantum machine learning has entered time-series forecasting through variational circuits, quantum neural networks, and quantum reservoir computing. The central evaluation question in much of this literature is predictive accuracy. Fellner, Kreplin, Tovey, and Holm benchmarked five quantum and three classical models across 27 time-series prediction tasks and found that, in many cases, quantum models struggled to match simple classical counterparts of comparable complexity (Fellner et al., 2026). Their quantum models were classically simulated without noise, providing an upper-bound setting rather than a hardware result. Quantum reservoir studies report a different part of the picture. Hamhoum et al. ran a gate-based quantum reservoir for multivariate forecasting on IBM Heron R2 hardware and reported mean squared errors of 0.0087 on Lorenz-63 and 0.0036 on ENSO (Hamhoum et al., 2025). A quantum reservoir approach to stock-price forecasting used a model of up to six transmon qubits and daily closing prices for 20 quantum-invested companies (Otieno et al., 2026). These studies establish that small quantum and hybrid forecasters can be trained or executed. They do not establish whether their raw outputs form a coherent quantitative system.

That distinction matters because many quantitative forecasts are not isolated scalars. A demand forecast may contain regional values that must sum to a national total. A risk forecast may contain ordered quantiles. A cumulative quantity cannot decrease. A share, probability, count, balance, or physical quantity may have a lower or upper bound that a valid forecast cannot cross. A model can therefore obtain a competitive point-error score while emitting a vector that cannot be used without repair. Conversely, a model with slightly worse point accuracy may be operationally preferable if its raw outputs are already coherent or if a small, transparent projection makes them coherent without damaging calibration.

Classical forecasting research has studied part of this problem for many years. Hierarchical reconciliation adjusts forecasts at different aggregation levels so that parts sum to aggregates. Wickramasuriya, Athanasopoulos, and Hyndman developed MinT reconciliation to produce coherent forecasts while minimising forecast-error variance under stated assumptions (Wickramasuriya et al., 2019). Panagiotelis et al. expressed reconciliation as projection onto a coherent set and showed conditions under which projection improves accuracy for a class of generalised-distance losses (Panagiotelis et al., 2021). Later work enforced non-negativity jointly with identity constraints (Wickramasuriya, Turlach, and Hyndman, 2020; Girolimetto, 2025). Projection and coherence enforcement are therefore not novel in themselves. The missing measurement is the raw violation that made repair necessary, compared across model classes under one protocol, and the cost or benefit of repairing it.

The label Quantum Quantitative Models requires care. A targeted manual search conducted for this study on 2026-12-16 found no paper, standard, or vendor page defining that exact phrase as an established model class. The phrase combines ideas that are often conflated. First, Large Quantitative Models were described by Gartner as modular, hybrid neural-network architectures built to process and analyse quantitative data (Gartner, 2026). SandboxAQ has marketed Large Quantitative Models trained on physics-grounded simulation data, including quantum-chemistry calculations (SandboxAQ, 2026). Those systems should not be assumed to require quantum hardware. Second, quantum machine learning forecasters use variational circuits, quantum reservoirs, or related quantum components to learn from classical time-series data. Third, fault-tolerant quantum algorithms for quantitative finance, such as amplitude-estimation methods for risk analysis, estimate quantities from specified stochastic models rather than learning a forecaster from data (Woerner and Egger, 2019; Matsakos and Nield, 2024). Treating these three objects as one model class would make the research question untestable.

This paper therefore defines Quantum Quantitative Models operationally. In this study, a Quantum Quantitative Model is a hybrid quantum-classical forecasting system in which a quantum circuit, quantum reservoir, or quantum feature transformation contributes to producing a quantitative forecast vector whose components are subject to known hard constraints. The definition is a study construct, not a claim that the field has adopted the term. It excludes purely classical Large Quantitative Models, even when their training data were generated by quantum-chemistry simulation. It also excludes amplitude-estimation risk algorithms that do not learn forecast outputs from observed series. This narrow definition makes the mechanism testable: if the quantum layer changes the distribution or structure of raw constraint violations, that change should be visible before any projection gate repairs the output.

Nevertheless, no study found so far makes hard-constraint and identity violation, including non-negativity, bounds, monotonicity, parts summing to a total, and quantile order, the primary endpoint for quantum and hybrid quantum-classical forecasters against classical and foundation-model baselines, with a deterministic projection gate and its accuracy, calibration, and shot-noise cost. The gap is a lack of research inside a crowded field, combined with an unresolved practical problem. Accuracy benchmarks do not reveal whether raw quantum forecasts are coherent. Reconciliation research shows how to repair classical forecasts but does not price repair for quantum encoding, expectation readout, reservoir dynamics, or finite-shot measurement. Quantum finance research estimates risk from specified models but does not audit learned forecast coherence.

Therefore, this study asks whether the quantum layer introduces characteristic quantitative-identity violations through encoding quantisation, expectation-value readout, reservoir memory, or finite-shot sampling; whether a deterministic projection gate must repair those violations; and whether repair erases any accuracy or calibration benefit that the quantum layer appeared to provide. The study is guided by three research questions.

**RQ1.** How frequently, and by how much, do classical, foundation-model, and simulated quantum or hybrid forecasters violate known hard constraints before repair when they receive identical hierarchical and bounded forecasting tasks?

**RQ2.** Which quantum mechanism channel, if any, explains characteristic violation patterns: encoding quantisation, expectation-value readout scaling, reservoir fading memory, finite-shot sampling, or training failure?

**RQ3.** What does deterministic projection or violation-triggered abstention cost or gain in accuracy, calibration, coverage, and sampling effort, and does any quantum-layer benefit survive repair?

The contribution is threefold. Theoretically, the study separates accuracy from identity coherence and tests whether quantum-specific computation creates characteristic incoherence modes. Methodologically, it specifies a pre-registered, violation-first audit with common tasks, common origins and horizons, raw-output preservation, projection and abstention gates, and failure counting. Practically, it gives researchers and forecasting-system designers a decision rule for when a quantum forecaster may emit numbers directly, when it must project them, and when it should abstain or fall back to a classical coherent forecast. A new combination of quantum computing and quantitative modelling is not, by itself, treated as a discovery. The combination is justified only if the violation-and-repair mechanism produces evidence that neither parent literature provides alone.

The rest of the paper is structured as follows. Section 2 reviews quantum forecasting, quantum risk algorithms, reconciliation, and training limits, ending with the gap. Section 3 develops the mechanism hypotheses. Section 4 specifies the audit design. Section 5 reports the pre-registered results. Section 6 defines robustness checks. Section 7 discusses theoretical, methodological, and practical implications. Section 8 states limitations, and Section 9 concludes with recommendations conditional on the generated evidence.

## 2. Literature review

### 2.1 Quantum and hybrid forecasting is evaluated mainly by accuracy

Variational quantum machine learning and quantum reservoir computing provide two routes to learned quantum forecasting. Variational models train parameterised circuits, whereas reservoir models use fixed quantum dynamics with a trained classical readout. Fellner et al. compared five quantum and three classical models over 27 prediction tasks drawn from three chaotic systems, using extensive hyperparameter optimisation and noiseless classical simulation of the quantum models (Fellner et al., 2026). Their central finding was cautionary: quantum models often struggled to match simple classical models of comparable complexity. That result is important because it prevents a coherence audit from becoming a search for a quantum advantage that the accuracy evidence does not support. However, the benchmark did not make identity violation, hierarchical coherence, projection, or finite-shot sampling cost an endpoint.

Reservoir studies show that small quantum systems can produce competitive forecasts in restricted settings. Hamhoum et al. reported Lorenz-63 and ENSO errors for a gate-based quantum reservoir executed on IBM Heron R2 hardware, with performance on par with a classical reservoir on Lorenz-63 and above learned recurrent networks on both tasks in their comparison (Hamhoum et al., 2025). The EPJ Quantum Technology reservoir study modelled daily closing prices for 20 quantum-invested companies using up to six transmon qubits (Otieno et al., 2026). Mourya, Leipold, and Adhikari proposed contextual quantum neural networks for stock-price prediction using major listed companies (Mourya et al., 2026). These studies vary in task, data, and execution setting. Their common limitation for the present question is that a forecast for one series, or several independently scored series, can look acceptable while the joint vector violates an accounting identity or bound.

The known result is therefore narrower than a general claim about Quantum Quantitative Models. Small quantum and hybrid forecasters exist, and some perform competitively on selected tasks. What remains debated is whether they outperform strong classical baselines once task difficulty, model complexity, simulation assumptions, and sampling cost are controlled. Identity coherence is a separate dimension that accuracy benchmarks leave unmeasured.

### 2.2 Quantum quantitative finance is not the same object

Quantum algorithms for finance include a second literature that should not be merged with learned forecasting. Woerner and Egger proposed quantum amplitude estimation for value-at-risk and conditional value-at-risk, with a near-quadratic theoretical speed-up and a simulated two-asset portfolio (Woerner and Egger, 2019). Matsakos and Nield developed quantum Monte Carlo methods for market and credit risk by implementing stochastic models in quantum circuits and integrating them with amplitude estimation (Matsakos and Nield, 2024). These are important quantitative-finance algorithms, but they estimate risk from specified stochastic processes. They do not learn a multivariate forecast vector from historical observations, and their outputs do not answer whether a learned quantum forecaster respects parts-sum-to-total or quantile-order constraints.

Large Quantitative Models create a third source of terminology confusion. Gartner described them as modular, hybrid architectures for quantitative data and positioned them for forecasting, simulation, risk, optimisation, and scenario planning where general-purpose language models may create accuracy and compliance risks (Gartner, 2026). SandboxAQ's public material links its Large Quantitative Models to physics-grounded simulation data, including quantum-chemistry calculations (SandboxAQ, 2026). Training on data produced by quantum simulation does not make the deployed forecaster a quantum model. For that reason, this paper does not use Large Quantitative Model performance claims as evidence for QQM performance. The Gartner and vendor material motivates the quantitative-coherence problem; it does not define the experimental arm.

### 2.3 Reconciliation owns projection, but not the violation-first audit

Hierarchical forecasting begins from a simple identity: lower-level values sum to higher-level aggregates. Hyndman et al. combined forecasts across levels so that they added up (Hyndman et al., 2011). MinT reconciliation used the forecast-error covariance to produce coherent forecasts with minimum trace under its assumptions (Wickramasuriya et al., 2019). The geometric view clarified reconciliation as projection onto the coherent subspace and identified losses for which projection is guaranteed to improve accuracy when the truth lies in that subspace (Panagiotelis et al., 2021). Non-negative reconciliation addressed the fact that coherent forecasts can still be negative, enforcing identity and non-negativity jointly (Wickramasuriya et al., 2020). Girolimetto compared non-negative reconciliation methods and suggested future metrics that explicitly account for sign violations (Girolimetto, 2025).

This literature changes the claim that a QQM paper can make. A deterministic projection gate is an established repair mechanism. Its accuracy effect may be positive, negative, or mixed by level, horizon, and quantile. The contribution cannot be the invention of projection. The possible contribution is the audit inversion: measure raw violations first, compare them across classical, foundation-model, and quantum arms on identical tasks, identify whether the quantum layer creates a distinctive violation signature, and then price projection or abstention. Without the raw measurement, a repaired forecast hides whether the underlying model was nearly coherent or required a large correction.

The same point applies to bounds and quantile order. Clipping a negative forecast to zero, sorting crossing quantiles, or rescaling parts to match a total can produce a valid vector. Those operations may also move probability mass, narrow or widen intervals, and conceal model failure. A violation-first audit records the size and location of the correction before deciding whether repair is benign.

### 2.4 Training and sampling limits bound the quantum arm

Variational quantum models face optimisation limits that a forecasting audit must report rather than hide. McClean et al. showed that, for a wide class of parameterised circuits, the probability that a gradient component is non-zero to fixed precision can become exponentially small as qubit count grows (McClean et al., 2018). Barren plateaus do not apply in the same way to reservoir models with fixed dynamics and trained readouts, but they bound claims for trainable variational forecasters. Training failure, stalled optimisation, and seed sensitivity are therefore outcomes of the audit, not inconveniences to be removed after the fact.

Finite-shot measurement creates a second quantum-specific channel. An expectation value estimated from a finite number of measurement shots contains sampling variation. When that estimate is scaled into a forecast, sampling variation can move a value across a bound, disturb a sum identity, or reverse adjacent quantiles. Increasing shots can reduce that variation, but shots are a cost and may interact with hardware access, queue time, calibration drift, and reproducibility. A simulator-only study can isolate finite-shot sampling as a mechanism. It cannot support claims about deployed hardware performance unless hardware access, device, calibration period, shot count, and repeatability are verified and reported.

Data encoding creates a third channel. Classical values must be loaded into quantum states or reservoir inputs through a chosen encoding. Quantisation, scaling, angle wrapping, feature truncation, and readout normalisation can all change the relationship between components of a forecast vector. If parts and totals are encoded or read out through different scales, identity error may be produced by representation rather than by the forecasting dynamics. The audit must therefore separate encoding and readout artefacts from reservoir or circuit behaviour.

### 2.5 Gap

The literature establishes four facts. Quantum and hybrid forecasters can be built at small scale, but accuracy evidence is mixed and often simulator-based. Quantum risk algorithms address specified stochastic models, not learned coherent forecast vectors. Classical reconciliation already provides projection onto coherent and non-negative sets, sometimes improving accuracy. Variational training and finite-shot sampling impose quantum-specific failure and cost channels. The specific problem is that these literatures measure different objects: accuracy without identity, repair without a cross-class raw-violation audit, and quantum computation without a quantitative-coherence endpoint.

Fellner et al. provide the clearest example. Their benchmark asks whether quantum models predict chaotic time series as accurately as classical models. It does not ask whether the raw outputs sum to a total, respect bounds, preserve quantile order, or remain coherent after finite-shot sampling. Hamhoum et al. and the reservoir stock-forecasting study likewise report predictive error rather than identity violation. Reconciliation studies repair incoherence but do not test quantum encoding or measurement mechanisms. Consequently, a practitioner cannot tell from the existing evidence whether a quantum forecaster's apparent accuracy survives the repair required to emit usable quantitative numbers.

No study found so far makes hard-constraint and identity violation the primary endpoint for quantum and hybrid quantum-classical forecasters against classical and foundation-model baselines, with a deterministic projection gate and its accuracy, calibration, and shot-noise cost. This study occupies that gap with a pre-registered audit rather than a model-class claim.

## 3. Mechanism and hypotheses

### 3.1 Forecast vectors and hard constraints

Let a forecasting task produce a raw vector \(\hat{y}\) at a given origin and horizon. The vector may contain bottom-level components, aggregates, bounded quantities, cumulative values, shares, or predictive quantiles. A known feasible set \(\mathcal{C}\) defines the values that a valid forecast may take. The audit records whether \(\hat{y}\) belongs to \(\mathcal{C}\), and if it does not, how far it lies from feasibility under pre-registered normalised measures.

Five constraint families are included. Non-negativity requires each applicable component to be at least zero. Bounds require each component to remain within a known lower and upper limit. Identity coherence requires parts to sum to their total at every hierarchy node. Monotonicity requires cumulative quantities not to decrease across the relevant horizon or threshold order. Quantile order requires a lower predictive quantile not to exceed a higher predictive quantile for the same series and horizon. Share or simplex constraints were not included: no share/simplex task was run.

The primary endpoint is raw violation before repair. For each forecast vector, the audit records an indicator for any violation, the number and type of violated constraints, and normalised magnitude measures. Identity magnitude is the absolute difference between the sum of parts and the forecast total, divided by a pre-registered scale such as the absolute total or a robust series scale when the total is near zero. Negative mass is the sum of absolute negative components divided by the same scale. Bound exceedance is distance outside the feasible interval divided by interval width or series scale. Quantile-crossing depth is the amount by which a lower quantile exceeds a higher quantile, divided by a pre-registered scale. The exact normalisation was fixed before confirmatory outcomes were inspected: scale = max(|forecast grand-total node|, 1); identity magnitude = max over aggregate nodes of |forecast aggregate − sum of its bottom members| / scale; non-negativity magnitude = sum of negative parts over all nodes / scale; bound magnitude = sum of amounts above verified node caps / scale (synthetic capacities only; no verified bounds exist for Labour or BPS, so the bound family is not applicable there); total magnitude = identity + non-negativity + bound. Any-violation uses identity > 1e-9 or any negative or bound excess.

### 3.2 Quantum mechanism channels

Four mechanism channels could make QQM violations different from classical violations.

First, encoding quantisation may disturb component relationships. If bottom-level values and totals are scaled, truncated, or encoded separately, small representation errors need not cancel in the sum identity. Bounded values near an encoding limit may also wrap, saturate, or lose resolution.

Second, expectation-value readout may concentrate violations near bounds. A bounded expectation value must be transformed into the scale of the forecast. Errors in that transformation can push values below zero or above a known maximum, especially when the true value lies near the boundary.

Third, reservoir memory may produce horizon-dependent identity drift. A quantum reservoir transforms input history through fading-memory dynamics. If different hierarchy levels retain history differently, their forecasts may drift apart as horizon increases, even when each level remains individually plausible.

Fourth, finite-shot sampling may create stochastic violations. Independent shot noise across components can break a sum identity or reverse quantiles even when the exact expectation-value forecast is coherent. The violation rate should then fall as shot count rises, creating a measurable coherence-versus-sampling-cost trade-off.

Training failure is a competing explanation. A variational model that fails to optimise may violate constraints simply because it forecasts badly. The audit therefore records optimisation diagnostics, seed variation, and accuracy jointly with violation. A violation pattern that disappears after conditioning on poor accuracy should not be interpreted as a distinctive quantum mechanism.

### 3.3 Hypotheses

**H1: Finite-shot sampling increases raw violation.** Holding the trained model, task, origin, and horizon fixed, lower shot counts will produce higher identity, bound, and quantile-order violation rates than exact expectation-value simulation. The shot grid is 64, 256, and 1,024 shared shots, against exact expectation-value simulation.

**H2: Readout scaling concentrates bound violations near feasible limits.** Quantum and hybrid arms will show larger bound exceedance for series whose true values lie near a lower or upper bound than for series in the interior, after accounting for forecast accuracy.

**H3: Reservoir memory creates horizon-growing identity drift.** Quantum reservoir forecasts will show identity residuals that grow with horizon more strongly than matched classical reservoir or classical statistical baselines. The horizon set is 1, 3, 6, and 12 months for public data, matched steps for synthetic.

**H4: Projection changes the ranking implied by raw accuracy.** At least one model-class ranking by raw point accuracy or proper score will change after deterministic projection, or the projection delta will differ materially by hierarchy level, horizon, or quantile. No materiality threshold was pre-registered; ranking changes and projection deltas are reported descriptively by dataset and horizon.

**H0: No characteristic quantum violation mode.** After matching task, horizon, accuracy, and readout scale, quantum and hybrid arms will show violation patterns indistinguishable from classical arms, and projection will have similar accuracy and calibration effects. This null is a publishable boundary result because it would show that coherence repair, rather than quantum computation, is the operative layer.

## 4. Study design

### 4.1 Design overview

The study is a pre-registered, simulator-first audit. Synthetic identity-known hierarchical and bounded series provide exact feasible sets and controlled distance to bounds. Public bounded or hierarchical series test whether the findings survive outside a generated environment. All model classes receive identical tasks, forecast origins, horizons, and evaluation windows wherever their input requirements allow. Any unavoidable coverage difference will be reported as a design limitation rather than hidden through selective comparison.

The primary comparison is raw violation before repair. Projection and abstention are secondary interventions applied to the same raw forecasts. This ordering prevents the gate from concealing the behaviour being audited. A clean negative result, in which violations are small, projection is approximately free, and no quantum-specific mode appears, is an acceptable outcome.

### 4.2 Data

The synthetic confirmatory hierarchy follows the pilot generator exactly: 6 bottom-level series, 2 groups, and a total (9 nodes), length 300 steps, capacities at the 0.995 quantile × 1.03, capped, with fresh seeds 101, 211, 307, 401, and 503 (pilot seeds 11/23/37/41/53 excluded), origins 240–287 inclusive (48 per seed), and horizons 1/3/6/12. A cumulative monotonicity task is included for synthetic data only: additional readout models at steps 1–12 for the total node, cumulative forecast path formed by cumulative summation, drops scaled by final cumulative truth. Probabilistic tasks require ordered quantiles at levels 0.1, 0.5, and 0.9. Generator parameters, identical in pilot and confirmatory code except series length (260 pilot, 300 confirmatory), are as follows. Each of the six bottom series (groups [0, 1, 2] and [3, 4, 5], plus total; aggregates are exact sums) is generated in log space with base level Uniform(18, 42), log-linear trend Uniform(-0.0012, 0.0022) per step, period-7 seasonality with amplitude Uniform(0.10, 0.28) and phase Uniform(0, 2pi), a period-28 harmonic at 0.45 times that amplitude with half the phase, and Gaussian AR(1) log-noise with coefficient 0.72 driven by a common shock N(0, 0.055) shared across bottom series (implied innovation correlation 0.35) plus idiosyncratic shocks N(0, 0.075); bottom values are the exponential of the log process. No intermittency (zero-inflation) process and no explicit share-concentration parameter were included; shares are induced by the independent bottom-level draws. Capacities are 1.03 times the empirical 0.995 quantile of each bottom series over its full generated length, with bottom values capped at capacity; distance to bound was not separately controlled or stratified. Random draws use NumPy default_rng seeded directly with the dataset seed.

Public primary dataset: Nixtla HierarchicalData Labour, 57 series (32 bottom), monthly February 1978 to November 2020 in the downloaded bundle (514 rows), bundle SHA-256 6512d9aa80f111ee26480bc6f3f4eb3b5655d4ceecc384933100edc85adf704b, historical identity residuals verified to floating-point precision (max 1.82e-12). Source data: Australian Bureau of Statistics, CC BY 4.0, attribution required. Public secondary dataset: US Census Building Permits Survey state monthly housing units authorised by building permits, estimates with imputation, by 1-unit, 2-unit, 3–4 unit, and 5+ unit structures; hierarchy 50 states plus DC → 9 Census divisions → 4 Census regions → United States, crossed with structure type (204 bottom series, 325 nodes including structure totals); frozen window January 2000 to October 2026 (322 months), vintage pinned by hash manifest SHA-256 a53920a11b1e7a6305d4f781acc24230e1e03afff097bed0e9e96a99eb8ddb63, not refreshed after timestamping. TourismLarge was replaced by BPS before any confirmatory outcome was inspected because its 228 months cannot supply 240 paired vectors per horizon. Traffic is excluded: bound semantics and underlying licence were not verified. No dataset was added, dropped, or substituted after outcome inspection.

Sample size: paired pilot differences in violation magnitude (240 vectors, generated) gave a largest required paired sample of 69 vectors for a 0.01 magnitude difference at two-sided alpha 0.05 and power 0.80 before clustering; inflated by a design effect of 3 for seed/origin/hierarchy clustering and rounded up to the frozen minimum of 240 paired vectors per dataset and horizon. Public origins are the most recent 240 eligible origins per dataset and horizon under an expanding training window with a minimum of 60 training months; synthetic origins give 5 seeds × 48 = 240 paired vectors per horizon. Fixed sample; no optional stopping.

### 4.3 Model arms

Four arms will be compared.

**Arm 1: Classical forecasters.** Seasonal naive (public: value 12 months before target; synthetic: value 7 steps before target), ridge independent, ridge bottom-up, and a classical reservoir (16 units, fixed feature map per node). Baselines must be strong enough that a quantum result cannot be explained by a weak comparator.

**Arm 2: Time-series foundation model.** `amazon/chronos-t5-base`, Apache-2.0, pinned revision ad294eaacead15db499b740ea4122266dd2a81a2, model.safetensors SHA-256 44a2eef44aa13d9048a625ea289beb1ea5d709d7b2044f72134c974132644bf2, zero-shot secondary subset: every fifth origin (48 origins per public dataset), all hierarchy series independently, context capped at the most recent 120 months, 20 samples per series/origin, batches of at most 8 series (reduced to 4 on 2026-12-18 for memory, within the frozen cap), quantiles 0.1/0.5/0.9 from samples, seed 20261216. TimesFM 2.5 was not run. The foundation arm tests whether large-scale pretraining produces coherent raw vectors without explicit constraint enforcement.

**Arm 3: Simulated quantum or hybrid forecaster.** 4-qubit exact statevector simulation, hybrid readout (10 Z/ZZ quantum expectations plus lag features), independent per-node models, fixed quantum feature map per node, ridge readout (lambda 1.0) refit at every origin on an expanding window. No variational training exists in this design; training failure is counted as non-finite readout weights or forecasts (zero occurred). Simulation uses a custom exact statevector implementation written directly in NumPy (4 qubits, 16 complex amplitudes; no external quantum SDK and no hardware). The fixed quantum feature map has 60 non-trainable random parameters per node (a 13 x 4 input projection with entries N(0, 0.55) and 8 fixed rotation offsets, 2 layers x 4 qubits, Uniform(-0.6, 0.6)) and no trainable quantum parameters; the only fitted parameters are the 24 ridge-readout coefficients per node, horizon, and origin (23 hybrid features plus intercept, lambda = 1.0). Run-time Python and NumPy versions were not recorded in the run artefacts. Exact expectation-value simulation provides the no-shot-noise reference.

**Arm 4: Finite-shot quantum or hybrid forecaster.** Shared-shot bitstring sampling at 64/256/1,024 shots: all Z and ZZ expectations from the same sampled outcomes, lag features exact, readout weights from the quantum-exact model at the same origin/horizon. Quantum hardware is excluded; the paper is explicitly simulator-only.

Features: 13 features in both cases. Synthetic: 21-step window, lags 1/2/3/7/14/21, period-7 calendar terms. Public monthly: 25-month window, lags 1/2/3/6/12/13/24 months, means over 3/12 months, 25-month SD, 12-month difference, recent-12 vs prior-12 mean difference, annual sine term. Standardisation by training-feature mean/SD per node/origin/horizon, intercept included and penalised. Where feasible, a classical readout matched to the quantum readout will be included as an ablation. This control tests whether violation patterns come from the quantum transformation or from scaling and output-head design.

### 4.4 Projection and abstention gates

The deterministic projection gate maps a raw forecast vector to the nearest feasible vector under a pre-registered distance and constraint set. Least-squares over the bottom level with bounds [0, capacity] for synthetic and [0, ∞) for public data, aggregates by summation, applied to point forecasts and to each quantile level separately; public projection computed with Lawson–Hanson NNLS, verified equal-objective to the pilot solver on a BPS sample before analysis.

The abstention gate withholds the quantum or hybrid forecast when raw violation magnitude exceeds a pre-registered tolerance and substitutes a ridge bottom-up fallback. Tolerances are 0/0.01/0.03/0.05/0.10 to produce a coverage-risk curve. Abstention is not counted as a correct forecast. The audit reports coverage, fallback frequency, accuracy among emitted forecasts, accuracy including fallback, and calibration under both policies.

Projection distance and the coordinates absorbed by repair will be recorded. A small headline accuracy change can hide a large correction concentrated at one hierarchy level or quantile. Results will therefore be reported by level, horizon, constraint type, and distance to bound.

### 4.5 Outcomes

The primary outcomes are raw any-violation rate, violation rate by constraint family, and normalised violation magnitude before repair. Secondary outcomes are point accuracy, probabilistic score, interval coverage and width, calibration error, projection distance, accuracy and calibration change after projection, abstention coverage and risk, training-failure rate, encoding cost, simulation time, and finite-shot cost. Proper score: pinball loss at 0.1/0.5/0.9; no log score for reconciled-vs-unreconciled contrasts. Quantile 0.1/0.9 offsets are residual quantiles from the most recent up-to-60 training label times; crossing is zero by construction for residual-offset arms unless offsets are degenerate. Log score will not be used for reconciled-versus-unreconciled comparisons where reconciliation makes it improper for the intended contrast.

Invalid, missing, non-numeric, truncated, or non-converged outputs will be counted. Parsing and encoding failures will be reported separately from constraint violations, but they will not be dropped silently. A model that fails to emit a vector has not produced a coherent forecast.

### 4.6 Procedure and pre-registration

Before confirmatory generation, the study will pre-register datasets, synthetic-generator parameters, model checkpoints and revisions, prompts or input formatting where applicable, encodings, seeds, origins, horizons, shot counts, tolerances, metrics, normalisations, exclusion rules, and statistical tests. Pilot runs used to estimate variance or debug code are design calibration only and excluded from confirmatory evidence; pilot median magnitudes were ridge 0.0299, quantum exact 0.0413, reservoir 0.0464. Pilot finite-shot sampling was independent-observable, superseded by shared-shot confirmatory sampling.

Raw forecasts will be stored before projection. Each record will contain task identifier, origin, horizon, model arm, seed, shot count, raw vector, feasible-set definition, violation measures, projected vector, abstention decision, accuracy and calibration inputs, runtime, and failure status. Code and configuration hashes will be recorded so that every table can be regenerated from stored raw outputs.

### 4.7 Analysis plan

Violation rates will be compared across arms using paired task-origin-horizon units. Cluster bootstrap (10,000 resamples, seed 20261217): origin blocks within dataset strata (synthetic seed × origin; public origin date), carrying all horizons together; two-sided bootstrap p-values with +1 correction, Holm-adjusted across the three primary contrasts at alpha 0.05; 95% percentile intervals. Primary contrasts pooled across datasets and horizons (2,880 paired vectors); per-dataset/horizon effects secondary descriptive. Magnitude outcomes will be summarised with medians, quantiles, and tail measures because a low mean violation can coexist with rare large incoherence.

Mechanism analysis will test the pre-registered channels directly. Shot-count analysis will estimate violation as a function of shots within the same trained model. Bound analysis will stratify by true distance to the feasible limit. Horizon analysis will estimate identity residual growth by arm. Accuracy-conditioned analysis will test whether violation differences remain after accounting for point error or proper score. Training diagnostics will identify whether violations concentrate in failed or poorly optimised runs.

Projection analysis will report paired before-and-after differences by level, horizon, quantile, and constraint family. The analysis will allow benefit as well as cost. Abstention analysis will plot coverage against risk over the tolerance grid and compare always-project, project-or-abstain, and classical fallback policies. Multiple-comparison control for the three primary contrasts is Holm adjustment at alpha 0.05; other contrasts are secondary descriptive.

## 5. Results

Primary arms were analysed on 2026-12-17 under the pre-registered design (OSF, https://osf.io/6wehb/overview). Each primary contrast uses 2,880 paired forecast vectors pooled across five synthetic seeds, Labour, and Census BPS at horizons 1, 3, 6, and 12. Positive differences mean the first arm violated more. Intervals are cluster-bootstrap 95% intervals (10,000 resamples, origin clusters within dataset strata), with Holm-adjusted p-values. No invalid forecast vectors were produced. Chronos foundation-model results are a pre-registered secondary arm and are reported separately below; they are not merged into the primary contrasts.

### 5.1 Raw violation audit

Per-dataset mean differences show why the pooled mean cannot stand alone. Quantum exact minus ridge was 0.0064 to 0.0132 across the five synthetic seeds and 0.0004 on Labour, but 0.2097 on BPS, where the negative-part sum over 325 nodes, normalised by forecast total, has a heavy right tail. Quantum exact minus reservoir was -0.0067 to 0.0012 on synthetic seeds and -0.0013 on Labour, against 0.1080 on BPS. The BPS tail, not a uniform quantum penalty, drives the pooled means; medians near zero show the typical paired difference is small.

**Table 1. Primary contrasts (raw violation magnitude, paired)**

| Contrast | n paired | Mean diff | Median diff | 95% CI | Holm p |
|---|---:|---:|---:|---|---:|
| Quantum exact vs ridge independent | 2,880 | 0.0731 | 0.0012 | [0.0275, 0.1407] | 0.0006 |
| Quantum exact vs classical reservoir | 2,880 | 0.0347 | -0.0009 | [-0.0130, 0.1010] | 0.202 |
| Quantum shared shots 64 vs quantum exact | 2,880 | -0.0222 | 0.0002 | [-0.0595, -0.0012] | 0.030 |

### 5.2 Chronos foundation-model secondary arm

The Chronos foundation-model arm ran as a pre-registered secondary subset (every fifth origin, 48 origins per public dataset, 20 samples per forecast, context capped at 120 months). Chronos violated the hard identity in every forecast vector at every horizon on both public datasets (any-violation rate 1.00; no invalid values), confirming that violation rate alone does not discriminate between independent per-node forecasters. On Labour, Chronos mean violation magnitude was 0.0039 to 0.0062 across horizons 1 to 12, slightly above the ridge, reservoir, and quantum arms at short horizons (paired mean difference versus quantum exact +0.0018 at horizon 1, +0.0005 at horizon 12). On BPS, Chronos mean magnitude was 0.0891 to 0.1239; it violated more than quantum exact at horizon 1 (paired mean difference +0.0206) but substantially less at horizons 6 and 12 (-0.0924 and -0.9373), where the other arms' BPS tail grows sharply. Chronos interval coverage stayed below the nominal 0.80 at every horizon (Labour 0.69 to 0.73; BPS 0.47 to 0.51, from 20 samples), so its sampled intervals were overconfident on these hierarchical tasks. These secondary results support the same recommendation as the primary contrasts: report raw violation magnitude, with medians and per-dataset effects, beside accuracy for foundation forecasters as well.

### 5.3 Mechanism decomposition

Reducing shots did not increase violation. Pooled mean magnitude for quantum exact versus shared-shots 64/256/1,024 was 0.0038 versus 0.0039/0.0038/0.0038 on Labour and 0.4993 versus 0.4322/0.5197/0.5268 on BPS; across synthetic seeds exact ranged 0.0298–0.0502 and shots-64 0.0309–0.0499, with no monotone shot-count pattern. The pre-registered shots-64 versus exact contrast was −0.0222 (95% CI [−0.0595, −0.0012], Holm p = 0.030; median 0.0002), driven by BPS (−0.0671 per-dataset mean) against +0.0001 on Labour and −0.0003 to +0.0013 on synthetic seeds. Median identity residual grew with horizon for every independent arm (Labour h1→h12: quantum 0.0019→0.0048, classical reservoir 0.0019→0.0071, ridge 0.0018→0.0044; BPS: quantum 0.0438→0.0982, reservoir 0.0477→0.1119, ridge 0.0383→0.0844), so horizon drift is not uniquely quantum (H3 not supported as a quantum-specific channel). Accuracy-conditioned quantum-versus-ridge magnitude difference by MAE-difference tercile (n = 960 each) was 0.1984 where quantum MAE was better by 10.79 on average, 0.0032 where MAE differed by +0.20, and 0.0176 where quantum MAE was worse by 19.66, so the pooled excess is concentrated in the BPS-tail tercile, not explained by uniformly worse quantum accuracy. Training failures were zero: no variational training exists in this design and no non-finite weights or forecasts occurred (0 invalid vectors in every cell). Monotonicity drops on the synthetic cumulative task were 0.000 mean drop rate for ridge, reservoir, and quantum exact across all five seeds. Quantile crossing was zero by construction for residual-offset arms.

**Table 2. Mechanism-channel tests**

| Channel | Pre-registered contrast | Estimate | Uncertainty interval | Interpretation |
|---|---|---:|---:|---|
| Finite-shot sampling | Shots 64 vs exact, pooled mean diff | −0.0222 | [−0.0595, −0.0012], Holm p = 0.030 | H1 not supported; no added violation at 64 shots |
| Readout scaling | Bound violation by distance to limit | Not computed | — | No verified public bounds; synthetic bound medians 0; distance-to-limit stratification not computed |
| Reservoir memory | Median identity h1→h12, Labour quantum vs reservoir | 0.0019→0.0048 vs 0.0019→0.0071 | descriptive | Drift shared with classical reservoir; H3 quantum-specific form not supported |
| Encoding quantisation | Violation by encoding ablation | Not run | — | No encoding ablation was run |
| Training failure | Failed vs converged runs | 0 failures, 0 invalid vectors | — | No variational training; channel not applicable |
| Classical-readout control | Quantum vs ridge/reservoir | +0.0731 vs ridge; +0.0347 vs reservoir | [0.0275, 0.1407]; [−0.0130, 0.1010] | Excess vs ridge only; not significant vs memory-matched reservoir |

### 5.4 Projection and abstention consequences

Full joint projection at horizon 12 changed quantum-exact MAE by +2.42%/+1.71%/−0.59%/−0.45%/+0.62% across synthetic seeds 101/211/307/401/503, −0.71% on Labour, and −4.26% on BPS. Coverage fell after projection at h12 in every dataset (quantum exact: synthetic seed 101 0.639→0.479, Labour 0.608→0.228, BPS 0.584→0.197) and interval width narrowed (Labour 28.02→18.26; BPS 1054.75→750.76), because each quantile level was projected separately toward coherence. Median projection distance at h12 for quantum exact was 0.0257 (synthetic seed 101), 0.0025 (Labour), and 0.0789 (BPS). Abstention with ridge bottom-up fallback (pooled, quantum exact): tolerance 0.01 coverage 0.345, MAE with fallback 162.11; 0.03 coverage 0.541, MAE 162.87; 0.05 coverage 0.712, MAE 165.86; 0.10 coverage 0.883, MAE 171.82; tolerance 0 coverage 0.000, MAE 162.13. Pooled abstention MAE is BPS-scale-dominated and must be read with per-dataset results. Separate repair ablations were not run: clip-only, identity-only, and quantile-sorting-only repairs, projected pinball change, and effects by hierarchy level were not computed.

**Table 3. Projection and abstention deltas (quantum exact, horizon 12 unless stated)**

| Policy | Accuracy change | Proper-score change | Coverage change | Width change | Projection distance | Coverage emitted | Fallback rate |
|---|---|---|---|---|---|---|---|
| No repair | Reference | Reference | Reference | Reference | 0 by definition | 1.000 | 0.000 |
| Full joint projection | MAE +2.42%/+1.71%/−0.59%/−0.45%/+0.62% synthetic seeds 101/211/307/401/503; −0.71% Labour; −4.26% BPS | Not computed | Fell in every dataset (e.g. Labour 0.608→0.228; BPS 0.584→0.197) | Narrowed (Labour 28.02→18.26; BPS 1054.75→750.76) | Median 0.0257 synthetic seed 101; 0.0025 Labour; 0.0789 BPS | 1.000 | 0.000 |
| Project or abstain (pooled, ridge bottom-up fallback) | MAE with fallback 162.11–171.82 across tolerances 0.01–0.10 | Not computed | Not computed | Not computed | As full projection | 0.345–0.883 across tolerances 0.01–0.10 | 0.117–0.655 |

Separate clip-only, identity-only, and quantile-sorting-only repair ablations were not run.

### 5.5 Stated accuracy versus audited coherence

Horizon-12 rankings (best to worst; Chronos excluded as a secondary subset) were as follows. Synthetic seed 101 raw MAE: ridge bottom-up 10.66, classical reservoir 11.44, ridge independent 11.50, shots-1024 11.58, shots-256 11.59, quantum exact 11.59, shots-64 11.64, seasonal naive 13.24; projected MAE order was unchanged except quantum exact moved ahead of shots-256. Coherence (median magnitude): bottom-up/seasonal 0.0000, reservoir 0.0345, quantum exact 0.0380, ridge 0.0393. Coverage: seasonal 0.738, bottom-up 0.715, quantum exact 0.639, ridge 0.634, reservoir 0.595. Labour raw MAE: ridge 13.79, quantum exact 14.24, shots-1024 14.24, shots-256 14.25, shots-64 14.31, bottom-up 14.38, reservoir 14.69, seasonal 17.74; projected order identical. Coherence: bottom-up/seasonal 0.0000, ridge 0.0044, quantum exact 0.0048, reservoir 0.0071. Coverage: bottom-up 0.725, seasonal 0.679, ridge 0.617, quantum 0.608, reservoir 0.578. BPS raw MAE: seasonal 516.31, bottom-up 663.32, quantum exact 776.98, shots-1024 777.02, shots-256 777.10, shots-64 780.25, ridge 782.28, reservoir 794.98. Projected BPS MAE: seasonal, bottom-up 637.85, shots-256 743.57, shots-1024 743.88, quantum exact 743.90, ridge 746.70, shots-64 748.36, reservoir 776.93, so projection changed mid-table order on BPS (H4 descriptive support, no pre-registered threshold). BPS coherence: seasonal 0.0000, bottom-up 0.0011, ridge 0.0878, quantum exact 0.1068, reservoir 0.1156. BPS coverage: seasonal 0.728, bottom-up 0.676, ridge 0.609, quantum 0.584, reservoir 0.570. Any claim that a quantum arm is competitive must specify whether competitiveness refers to raw accuracy, repaired accuracy, calibration, coherence, sampling cost, or a combination of those endpoints.

## 6. Robustness checks

Robustness as run: shot grid 64/256/1,024 versus exact; horizons 1/3/6/12; five synthetic seeds; three datasets (synthetic, Labour, BPS); classical baselines seasonal naive, ridge independent, ridge bottom-up, classical reservoir; abstention tolerances 0/0.01/0.03/0.05/0.10; Chronos secondary subset. Direction of the primary conclusions was stable in sign across synthetic seeds and Labour, with magnitude dominated by the BPS tail. Encoding, qubit count, circuit depth, reservoir size, hierarchy depth, and projection-distance variations were not run; the wider robustness grid was not run.

Four sensitivity analyses are essential. First, exact expectation-value simulation will be compared with finite-shot sampling to separate model incoherence from measurement noise. Second, quantum readout will be compared with a matched classical readout to separate quantum dynamics from output scaling. Third, synthetic results will be compared with public-data results to test whether controlled identities create artificial effects. Fourth, always-project policies will be compared with project-or-abstain policies to test whether repair hides a useful failure signal.

Negative controls will also be reported. A classical forecaster followed by the same projection gate provides the repair baseline. A bottom-level-only forecaster whose aggregates are formed by summation provides a by-construction coherent comparator, although it may sacrifice aggregate-level information. A shuffled or degraded quantum negative-control arm was not run.

## 7. Discussion

### 7.1 Theoretical contribution

The theoretical contribution is to separate predictive accuracy from quantitative identity coherence in quantum forecasting. Existing accuracy benchmarks can show that a model predicts individual series well or poorly. They cannot show whether the joint forecast is a valid quantitative object. By defining QQM operationally and measuring raw violations before repair, the study tests whether quantum computation introduces a characteristic coherence signature or whether incoherence is a generic output-layer problem shared with classical models.

If finite-shot sampling is the dominant channel, the theoretical implication is that measurement budget belongs inside forecast evaluation, not outside it as an implementation detail. If readout scaling dominates, the problem is representation design rather than quantum dynamics. If reservoir memory produces horizon-growing identity drift, coherence becomes a dynamical property of the hybrid system. If the null holds, the implication is equally clear: quantum forecasters should inherit classical coherence machinery, and claims for QQM should focus on accuracy, cost, or another measured advantage rather than a new coherence behaviour.

### 7.2 Methodological contribution

The methodological contribution is a violation-first audit protocol. Raw outputs are preserved, feasible sets are explicit, failures are counted, and repair is treated as an intervention whose benefits and costs are measured. This protocol can be reused for classical, foundation-model, language-model, and quantum forecasters because the endpoint is defined by the forecast vector and its constraints, not by the internal model architecture.

The protocol also prevents three common reporting errors. It prevents a projected forecast from being presented as evidence that the raw model was coherent. It prevents a headline accuracy improvement from hiding damage at a particular hierarchy level or quantile. It prevents abstention from being counted as success without reporting coverage and fallback use. These safeguards are relevant beyond quantum computing wherever automated systems emit constrained numbers.

### 7.3 Practical implications

For quantum machine learning researchers, the implication is to report raw violation rate and magnitude beside accuracy, together with shot count, encoding, readout transformation, training-failure rate, and projection distance. A result obtained by exact simulation should be labelled as such and should not be presented as hardware performance.

For forecasting-system designers, the implication is to place a deterministic feasibility gate between any learned forecaster and downstream use when hard constraints are known. The gate should disclose how much it changed the forecast, by level and horizon. Large or repeated corrections should trigger investigation, abstention, or fallback rather than silent repair.

For quantitative practitioners and model-risk reviewers, the implication is to ask four questions of any proposed QQM system. What feasible set must the forecast satisfy? How often does the raw model violate it? What does projection do to accuracy and calibration? What sampling, hardware, and reproducibility cost is required to keep violations below tolerance? A vendor or research claim that answers only the accuracy question is incomplete for constrained quantitative use.

These recommendations are conditional on the generated evidence. If violations are negligible and projection is approximately free across arms, the practical recommendation becomes simpler: use the established projection gate and evaluate quantum models on accuracy and total cost. If violations are large but repair improves accuracy and calibration, raw incoherence may be acceptable inside a gated system. If repair removes the quantum arm's apparent benefit or abstention coverage is low, the quantum layer has not demonstrated operational value for the tested tasks.

### 7.4 Relationship to classical constraint audits

A parallel classical audit asks the same violation-first question across classical, foundation-model, and language-model forecasters. The present paper is distinct because its explanatory variables are quantum-specific: encoding, expectation readout, reservoir dynamics, finite-shot sampling, and variational training failure. The two studies should share constraint definitions and reporting standards where possible, but their results should not be merged unless tasks, origins, horizons, metrics, and raw-output records are identical. If the classical audit shows that the endpoint does not discriminate among model classes, the quantum arm should be interpreted cautiously because it may add cost and confounding without a measurable question.

## 8. Limitations

Primary and Chronos secondary results are reported above; analyses that were not run are disclosed as such, and the public repository and archived DOI must be inserted before submission. The prior-art search behind the gap statement was targeted and manual, not a systematic review. The correct wording is therefore “no study found so far,” not a claim of proven priority.

The proposed study is simulator-first. Simulator results can isolate encoding, readout, reservoir, and finite-shot mechanisms, but they cannot establish deployed hardware performance, queue time, calibration stability, or cost. Hardware claims require verified access and repeated runs across device conditions. Small qubit counts also limit external validity. Results from small simulated systems should not be extrapolated to large fault-tolerant systems by assertion.

Data loading remains a major boundary condition. The study makes no quantum random-access memory assumption. Encoding cost, feature truncation, and classical preprocessing are part of the system being audited. If encoding dominates runtime or violation, that result must be reported rather than treated as outside the model.

Public datasets may impose licence, identity-construction, and redistribution limits. Synthetic data provide exact identities but may not represent operational forecasting distributions. Foundation-model checkpoints may change over time, so exact revisions and settings must be pinned. Classical baselines must remain strong; otherwise, a quantum coherence advantage could reflect comparator weakness.

Finally, the QQM label itself is a limitation. It is proposed and operationally defined in this paper, not established by prior literature. Keeping QQM in the title makes the construct visible, but it also creates a burden: the introduction and abstract must state the definition plainly, separate classical Large Quantitative Models and amplitude-estimation risk algorithms, and avoid implying that a recognised model class already exists.

## 9. Conclusion

Quantum Quantitative Models should not be evaluated by accuracy alone when their outputs must satisfy hard quantitative constraints. This paper defines QQM operationally as hybrid quantum-classical forecasting of constrained vectors and proposes a pre-registered audit in which raw identity, bound, non-negativity, monotonicity, and quantile-order violations are measured before repair. Classical reconciliation already supplies projection machinery; the open question is whether quantum encoding, readout, reservoir memory, finite-shot sampling, or training failure creates characteristic violations and whether deterministic projection or abstention preserves any benefit after repair.

Overall, the audit finds a statistically supported mean violation excess for the simulated quantum arm against independent ridge, no significant excess against a classical reservoir, and no added violation from 64 shared shots, with all pooled means dominated by the BPS tail and typical (median) differences near zero. The recommendation is to report raw violation magnitude beside accuracy, with medians and per-dataset effects, before any coherence or advantage claim is made for a quantum quantitative forecaster. If the quantum layer is coherent and repair is cheap, that evidence strengthens the case for gated QQM systems. If repair is expensive, calibration is damaged, or abstention coverage is low, accuracy claims must be discounted accordingly. If no characteristic quantum violation mode appears, QQM should be treated as another forecaster inside classical coherence infrastructure, not as a separate quantitative paradigm.

## Declarations

**Funding:** This research received no external funding.

**Competing interests:** The author declares no competing interests.

**Author contributions:** Saurabh Kohli conceived and designed the study, developed the methodology and software, curated the data, performed the formal analysis and validation, prepared the visualizations, and wrote, reviewed, and edited the manuscript. The author is solely responsible for all aspects of the work.

**Data and code availability:** The source data used in this study are publicly available aggregate data from the Australian Bureau of Statistics Labour dataset, available under a Creative Commons Attribution 4.0 International licence, and the United States Census Bureau Building Permits Survey. The analysis scripts, configuration files, and run manifests supporting the results reported in this article will be made available at a public repository and archived DOI to be inserted at submission. The study pre-registration is available through the Open Science Framework at https://osf.io/6wehb/overview and was embargoed at the time of writing. The Chronos model was used under the Apache License 2.0 at pinned revision ad294eaacead15db499b740ea4122266dd2a81a2.

**Ethics statement:** This study did not involve human participants, human data, or animal subjects. It used publicly available aggregate data from the Australian Bureau of Statistics Labour dataset, available under a Creative Commons Attribution 4.0 International licence, and the United States Census Bureau Building Permits Survey. Ethical approval and informed consent were therefore not applicable.

**Declaration of generative AI and AI-assisted technologies in the writing process:** During the preparation of this work, the author used generative AI assistance under the author's direction to support manuscript drafting, code development, and analysis. The author reviewed, verified, and edited all AI-assisted material and takes full responsibility for the content of the publication, the accuracy of the analysis, and the interpretation of the results. The AI system is not an author and is not responsible for the work.


## References

Otieno, W., Zagoskin, A., Balanov, A. G., Totero Gongora, J., & Savel'ev, S. E. (2026). A quantum reservoir computing approach to quantum stock price forecasting in technology-markets. *EPJ Quantum Technology*, *13*(1), Article 97. https://doi.org/10.1140/epjqt/s40507-026-00563-2

Fellner, T., Kreplin, D. A., Tovey, S., & Holm, C. (2026). Quantum vs. classical: a comprehensive benchmark study for predicting time series with variational quantum machine learning. *Machine Learning: Science and Technology*, *7*(1), 010501. https://doi.org/10.1088/2632-2153/ae365f

Gartner, Inc. (2026, October 20). *Gartner Identifies the Top Strategic Technology Trends for 2027* [Press release]. https://www.gartner.com/en/newsroom/press-releases/2026-10-20-gartner-identifies-the-top-strategic-technology-trends-for-2027

Girolimetto, D. (2025). Non-negative forecast reconciliation: Optimal methods and operational solutions. *Forecasting*, *7*(4), 64. https://doi.org/10.3390/forecast7040064

Hamhoum, W., Cherkaoui, S., Laprade, J.-F., Ahmad, O., & Wang, S. (2025). *Multivariate time series forecasting with gate-based quantum reservoir computing on NISQ hardware*. arXiv:2510.13634.

Hyndman, R. J., Ahmed, R. A., Athanasopoulos, G., & Shang, H. L. (2011). Optimal combination forecasts for hierarchical time series. *Computational Statistics & Data Analysis*, *55*(9), 2579-2589. https://doi.org/10.1016/j.csda.2011.03.006

Matsakos, T., & Nield, S. (2024). Quantum Monte Carlo simulations for financial risk analytics: Scenario generation for equity, rate, and credit risk factors. *Quantum*, *8*, 1306. https://doi.org/10.22331/q-2024-04-04-1306

McClean, J. R., Boixo, S., Smelyanskiy, V. N., Babbush, R., & Neven, H. (2018). Barren plateaus in quantum neural network training landscapes. *Nature Communications*, *9*(1), 4812. https://doi.org/10.1038/s41467-018-07090-4

Mourya, S., Leipold, H., & Adhikari, B. (2026). Contextual quantum neural networks for stock price prediction. *Scientific Reports*, *16*(1), 4454. https://doi.org/10.1038/s41598-025-34413-5

Panagiotelis, A., Athanasopoulos, G., Gamakumara, P., & Hyndman, R. J. (2021). Forecast reconciliation: A geometric view with new insights on bias correction. *International Journal of Forecasting*, *37*(1), 343-359. https://doi.org/10.1016/j.ijforecast.2020.06.004

SandboxAQ. (2026, May 18). *SandboxAQ integrates its quantitative AI models with Anthropic's Claude via MCP* [Press release]. PR Newswire. https://www.prnewswire.com/news-releases/sandboxaq-integrates-its-quantitative-ai-models-with-anthropics-claude-via-mcp-302773174.html

Wickramasuriya, S. L., Athanasopoulos, G., & Hyndman, R. J. (2019). Optimal forecast reconciliation for hierarchical and grouped time series through trace minimization. *Journal of the American Statistical Association*, *114*(526), 804-819. https://doi.org/10.1080/01621459.2018.1448825

Wickramasuriya, S. L., Turlach, B. A., & Hyndman, R. J. (2020). Optimal non-negative forecast reconciliation. *Statistics and Computing*, *30*(5), 1167-1182. https://doi.org/10.1007/s11222-020-09930-0

Woerner, S., & Egger, D. J. (2019). Quantum risk analysis. *npj Quantum Information*, *5*(1), 15. https://doi.org/10.1038/s41534-019-0130-6

## Appendix A. Audit protocol checklist

1. Freeze feasible-set definitions for every task before model evaluation.
2. Store raw forecast vectors before clipping, sorting, reconciliation, or projection.
3. Count invalid, missing, non-numeric, truncated, and non-converged outputs separately.
4. Report violation rate and magnitude by constraint family, hierarchy level, horizon, and distance to bound.
5. Apply clipping, identity reconciliation, quantile sorting, and full joint projection as separate ablations.
6. Report accuracy, proper score, coverage, and width before and after each repair policy.
7. Evaluate abstention over a pre-registered tolerance grid with coverage and fallback rate.
8. Record encoding, readout transformation, qubit count, circuit or reservoir configuration, optimiser, seed, shot count, simulator or hardware device, runtime, and failure status.
9. Pin foundation-model and software revisions.
10. Regenerate every table from stored raw outputs and configuration hashes.

## Appendix B. Constraint definitions

**Identity coherence:** For every hierarchy node, the sum of child forecasts equals the parent forecast within a pre-registered numerical tolerance of 1e-9.

**Non-negativity:** Every applicable forecast component is greater than or equal to zero.

**Bounds:** Every applicable forecast component lies within its known lower and upper limits: synthetic capacities only; no verified bounds exist for Labour or BPS.

**Monotonicity:** Cumulative forecasts do not decrease across the ordered dimension specified by the task: cumulative synthetic total, steps 1–12.

**Quantile order:** For the same series and horizon, forecast quantiles are non-decreasing as the quantile level increases.

**Simplex validity:** Not applicable; no share/simplex task was run.

## Appendix C. Pre-registration shell

**Research questions:** RQ1, RQ2, and RQ3 as stated in Section 1.

**Primary endpoint:** Raw any-violation rate and normalised violation magnitude before repair.

**Secondary endpoints:** Accuracy, proper score, coverage, width, projection distance, abstention coverage and risk, training failure, encoding cost, simulation time, and finite-shot cost.

**Datasets:** Synthetic hierarchy (6 bottom, 2 groups, total; seeds 101/211/307/401/503); Nixtla HierarchicalData Labour (57 series, Feb 1978–Nov 2020, ABS CC BY 4.0); US Census BPS (204 bottom, 325 nodes, Jan 2000–Oct 2026, hash-pinned vintage). TourismLarge replaced by BPS and Traffic excluded before outcome inspection.

**Synthetic generator:** Pilot generator exactly (length 300 confirmatory, 260 pilot); 9 nodes (6 bottom in groups of 3, 2 groups, total); base Uniform(18, 42), trend Uniform(-0.0012, 0.0022)/step, period-7 seasonality amplitude Uniform(0.10, 0.28) plus 0.45x period-28 harmonic, AR(1) log-noise (0.72; common shock SD 0.055, idiosyncratic SD 0.075, implied innovation correlation 0.35), exponentiated; no intermittency or share-concentration parameter; capacities 0.995 quantile x 1.03 over the full series, capped; seeds 101/211/307/401/503 via NumPy default_rng; cumulative monotonicity task synthetic only; quantiles 0.1/0.5/0.9.

**Model arms and revisions:** Seasonal naive, ridge independent, ridge bottom-up, classical reservoir (16 units); Chronos-T5 base pinned revision ad294eaacead15db499b740ea4122266dd2a81a2 (secondary subset); 4-qubit exact statevector hybrid readout, ridge lambda 1.0; shared-shot 64/256/1,024. TimesFM 2.5 not run.

**Origins and horizons:** 240 paired vectors per dataset/horizon; public most recent 240 eligible origins, expanding window, minimum 60 training months; synthetic origins 240–287 per seed; horizons 1/3/6/12.

**Shot grid:** 64, 256, and 1,024 shared shots versus exact expectation-value simulation.

**Tolerance grid:** Abstention tolerances 0/0.01/0.03/0.05/0.10 with ridge bottom-up fallback.

**Sample-size justification:** Pilot paired SDs implied maximum 69 paired vectors for 0.01 difference at alpha 0.05, power 0.80; design effect 3; frozen minimum 240 per dataset/horizon.

**Statistical analysis:** Cluster bootstrap 10,000 resamples, seed 20261217, origin blocks within dataset strata; Holm across three primary contrasts at alpha 0.05; 95% percentile intervals; primary pooled n=2,880.

**Exclusion rules:** No silent exclusion; invalid outputs counted (0 occurred). No dataset added, dropped, or substituted after outcome inspection.

**Robustness grid:** As run in Section 6; the wider robustness grid and shuffled/degraded negative control were not run.

**Stopping rule:** Fixed sample, no optional stopping. Registry: OSF https://osf.io/6wehb/overview, registered 2026-12-17 00:18 America/New_York, embargo to 2030-12-16, pending embargo approval, no DOI issued yet, CC-BY 4.0, foreknowledge: observed data, not performed proposed analyses.

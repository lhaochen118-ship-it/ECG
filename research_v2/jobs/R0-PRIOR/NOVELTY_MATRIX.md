# R0-PRIOR — Novelty matrix (prior-art audit), v2

- Date: 2026-12-13.
- v2 supersedes v1, which used search snippets only. In v2, arXiv PDFs were downloaded and read with `pdftotext`,
  and arXiv, PMLR and NeurIPS abstract pages were opened. WebFetch still failed on arxiv.org, so all pages were read
  through curl; the sources are the same.
- Scope: claims A1–A5, B1 and C1 of the anytime-valid model-update certification project.
- Verification legend (`chk` column):
  - **F** = full text opened: the abstract plus the theorem, algorithm or definition statements relevant here.
    Sections read are noted.
  - **A** = abstract page (arXiv, PMLR or NeurIPS) or the first page of the PDF opened.
  - **S** = search snippet only; the host is not allowed (PubMed/PMC, journals, RePEc).
  - **NV** = not verified (from memory).
- **New since v1** (changes classifications): Abélès, Clerico, Flynn, Neu 2025 (ACFN), which gives anytime-valid CS
  under mixing via interleaved blocks, a lag-d drift envelope and a union bound; WSR App. B.6 "dKelly", which is a
  mixture of constant bets; Lindon 2026, which covers the pooled-OLS (participant-weighted) estimand.

## Reference key

| tag | reference | URL | chk |
|---|---|---|---|
| WSR ★ | Waudby-Smith & Ramdas, Estimating means of bounded random variables by betting, JRSSB 2024. Read: abstract; Thm 1 (null P^m: E[X_t\|F_{t−1}]=m, bounded); §4.4 hedged capital; App. B.3 aGRAPA, B.5 ONS-m, **B.6 dKelly** (average of D constant-or-predictable betting strategies is a test martingale); App. E.5 non-iid (simulation only; theory needs a **constant** conditional mean) | https://arxiv.org/abs/2010.09686 | F |
| HRMS | Howard, Ramdas, McAuliffe, Sekhon, Time-uniform, nonparametric, nonasymptotic CS, AoS 49(2) 2021 (EB CS) | https://arxiv.org/abs/1810.08240 | A |
| SHA | Shafer, Testing by betting, JRSS-A 2021 (arXiv preprint: "The language of betting…") | https://arxiv.org/abs/1903.06991 | A |
| SAVI | Ramdas, Grünwald, Vovk, Shafer, Game-theoretic statistics and SAVI, Stat. Sci. 2023 | https://arxiv.org/abs/2210.01948 | A |
| CR ★ | Choe & Ramdas, Comparing sequential forecasters, Oper. Res. Read: abstract; §4.2–4.4; Thm 1 (Hoeffding CS), Thm 2 (EB CS, \|δ̂_i\| ≤ 2c), **Thm 3**: exp(λΣδ̂_i − ψ_E(λ)V̂_t) and its mixtures over λ are e-processes for the **weak null H0w: Δ_t = (1/t)Σ δ_i ≤ 0 ∀t**, where δ_i is the conditional (predictable) expected score difference. No distributional assumptions; bounded scores | https://arxiv.org/abs/2110.00115 | F |
| PR22 | Podkopaev & Ramdas, Tracking the risk of a deployed model…, ICLR 2022 | https://arxiv.org/abs/2110.06177 | A |
| SKIT | Podkopaev, Blöbaum, Kasiviswanathan, Ramdas, Sequential kernelized independence testing, ICML 2023 | https://proceedings.mlr.press/v202/podkopaev23a.html | A |
| SPT | Podkopaev & Ramdas, Sequential predictive two-sample and independence testing, NeurIPS 2023 | https://arxiv.org/abs/2305.00143 | A |
| HZ | Henzi & Ziegel, Valid sequential inference on probability forecast performance, Biometrika 2022. E-values for score differences of competing forecasts; no assumptions on the DGP | https://arxiv.org/abs/2103.08402 | A |
| SMCS | Arnold, Gavrilopoulos, Schulz, Ziegel, Sequential model confidence sets (arXiv v4 Jan 2026). E-process/CS model confidence sets, time-uniform and nonasymptotic | https://arxiv.org/abs/2404.18678 | A (PDF p.1) |
| CO18 | Cutkosky & Orabona, Black-box reductions for parameter-free online learning in Banach spaces, COLT 2018 (coin-betting via ONS) | https://proceedings.mlr.press/v75/cutkosky18a.html | A |
| OJ | Orabona & Jun, Tight concentrations and CS from the regret of universal portfolio, IEEE TIT 2024 | https://arxiv.org/abs/2110.14099 | A |
| SR-2S | Shekhar & Ramdas, Nonparametric two-sample testing by betting, IEEE TIT 2024 (ONS bets) | https://arxiv.org/abs/2112.09162 | A |
| WS-CLT | Waudby-Smith et al., Time-uniform CLT and asymptotic CS, AoS 2024 | https://arxiv.org/abs/2103.06476 | A |
| HW26 | Holmes & Walker, Predicting fixed-sample test decisions enables anytime-valid inference, arXiv 2602.13872 | https://arxiv.org/abs/2602.13872 | A (PDF p.1) |
| KAH ★ | Kahan et al., Estimands in cluster-randomized trials, IJE 52(1) 2023 (participant- vs cluster-average) | https://pubmed.ncbi.nlm.nih.gov/35834775/ | S |
| KAH-T | Kahan et al., ICS in CRTs: TRIGGER case study, Clin. Trials 2023 | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10638852/ | S |
| KAH-D | Kahan et al., Demystifying estimands in cluster-randomised trials | https://arxiv.org/abs/2303.13960 | A |
| SPC | Seaman, Pavlou, Copas, confounding by cluster and ICS review, Stat. Med. 2014 | https://pmc.ncbi.nlm.nih.gov/articles/PMC4320764 | S |
| WCR | Hoffman, Sen, Weinberg, Within-cluster resampling, Biometrika 2001 (via secondary sources) | https://pmc.ncbi.nlm.nih.gov/articles/PMC5524605 | S |
| LIN-C ★ | Lindon, Anytime-valid inference in linear models with clustered outcomes, arXiv 2610.25613 (Oct 2026). Read: abstract; Thm 1 (exact Bayes-factor e-value for the Gaussian multivariate LM); **Assumption 1** (i.i.d. clusters, strong Gaussian approximation of cluster scores); **Thm 2**: cluster-robust **asymptotic** e-process for the **pooled-OLS** population projection; Cor 3–4 (anytime p-values, cluster-robust CS). Unequal cluster sizes allowed (§4) | https://arxiv.org/abs/2610.25613 | F |
| CONJ | Molitor, Gosciak, Lindon, Anytime-valid inference in conjoint experiments, arXiv 2610.28979 (asymptotic e-processes for OLS contrasts with clustered respondents) | https://arxiv.org/abs/2610.28979 | A (PDF p.1) |
| BER | Berger, Multiparameter hypothesis testing and acceptance sampling, Technometrics 1982 (IUT) | https://scilit.com/publications/d4301c6161f128a1c2f1609c25490645 | S |
| LTT | Angelopoulos, Bates, Candès, Jordan, Lei, Learn then Test (FWER via Bonferroni or fixed-sequence over a candidate grid) | https://arxiv.org/abs/2110.01052 | A |
| aLTT ★ | Zecchin, Park, Simeone, Adaptive Learn-then-Test, ICML 2025. Read: abstract; Defs 2.1–2.2 ((α,δ)-FWER/FDR sets); §3 per-candidate **betting e-processes** → anytime-valid p-values; Alg. 1 (adaptive acquisition policy Q_t, FWER rule e.g. Bonferroni/Holm, or FDR rule, early stopping) | https://proceedings.mlr.press/v267/zecchin25a.html | F |
| FS26 | Farzaneh & Simeone, Statistically valid post-training hyperparameter selection (monograph) | https://arxiv.org/abs/2606.25601 | A |
| LAD | Blum & Hardt, The Ladder, ICML 2015 | https://proceedings.mlr.press/v37/blum15.html | A |
| DAW | Dawid, Statistical theory: the prequential approach, JRSS-A 1984 | https://www.cs.ubc.ca/~murphyk/MLRG/dawid84Prequential.pdf | S |
| O2B | Cesa-Bianchi, Conconi, Gentile, On the generalization ability of on-line learning algorithms (NIPS 2001 / IEEE TIT 2004) | https://proceedings.neurips.cc/paper/2001/hash/01931a6925d3de09e5f87419d9d55055-Abstract.html | A |
| ACFN ★ (new) | Abélès, Clerico, Flynn, Neu, Linear bandits with non-i.i.d. noise, arXiv 2505.20017 (2025). Read: abstract; **Assumption 1 "mixing sub-Gaussianity"**: E[ε_t\|F_{t−d}] ≤ φ_d plus a conditional sub-Gaussian tail (implied by φ-mixing and boundedness); **Prop. 1/§4.2**: anytime-valid CS by splitting rounds into d interleaved blocks (delayed feedback), Ville per block, union bound; penalty **t·φ_d + d·log d** | https://arxiv.org/abs/2505.20017 | F |
| NOPD ★ | Bibaut, Kallus, Lindon, Near-optimal, near-calibrated, non-parametric sequential tests and CS with possibly dependent observations, arXiv 2212.14411. Read: abstract; Assumption 1 and Thm 1 (delayed-start normal-mixture SPRT; type-I error **asymptotic as burn-in → ∞**; dependence = martingale-difference structure via Strassen's SIP, **not mixing**) | https://arxiv.org/abs/2212.14411 | F |
| TUDCLT ★ | Ge & Liu, Time-uniform dependent central limit theory, arXiv 2610.29288 (v3 Dec 2026). Read: abstract; Assumption 2.1 (functional dependence decay, nonstationary); Thm 2.1 (ASIP); Thm 3.1/3.2 **asymptotic** CS; HAC estimator. §5 states that, to the authors' knowledge, **no nonasymptotic CSs are available** under their assumptions. The proof uses blocking (Berkes et al. 2014) | https://arxiv.org/abs/2610.29288 | F |
| CAF | Choe & Ramdas, Combining evidence across filtrations (adjusters) | https://arxiv.org/abs/2402.09698 | A |
| ACI-AV | Fang, Anytime valid conformal prediction on streaming time series, arXiv 2611.20905 (CS for running and rolling average miscoverage under shift) | https://arxiv.org/abs/2611.20905 | A (PDF p.1) |
| MR10 | Mohri & Rostamizadeh, Stability bounds for φ- and β-mixing processes, JMLR 2010 (blocking) | https://jmlr.org/papers/v11/mohri10a.html | S |
| BERB | Berbee 1979 coupling; Yu 1994 blocking (cited as the source of blocking in ACFN); Doukhan 1994 | — | NV (Yu 1994 seen as a citation in ACFN) |
| MAVE | Xia, Tong, Li, Zhu, adaptive estimation of the dimension reduction space, JRSSB 2002 (MAVE, OPG, rMAVE) | https://econpapers.repec.org/RePEc:bla:jorssb:v:64:y:2002:i:3:p:363-410 | S |
| X07 | Xia, A constructive approach to the estimation of dimension reduction directions, AoS 2007 (dMAVE) | https://arxiv.org/abs/math/0701761 | A |
| SMAVE | Wang & Yin, Sparse MAVE, CSDA 52(9) 2008 | https://ideas.repec.org/a/eee/csdana/v52y2008i9p4512-4520.html | S |
| SIR | Li, Sliced inverse regression, JASA 1991 | https://en.wikipedia.org/wiki/Sliced_inverse_regression | S |
| SAVE | Cook & Weisberg 1991, SAVE (discussion of SIR) | — | NV |
| RFM | Radhakrishnan, Beaglehole, Pandit, Belkin (Science 2024; arXiv preprint opened) | https://arxiv.org/abs/2212.13881 | A |
| KFB ★ | Kapla, Fertl, Bura, Fusing SDR with neural networks (arXiv 2104.10009; CSDA 168, 2022). Read: abstract; model E(Y\|X)=g(BᵀX); Thm 2 (span of the gradient outer product = span B); eqs. (12)–(17): **stage 1 NN-OPG** initial estimate; **stage 2 g_NN(x)=MLP(Vᵀx) with V on the Stiefel manifold S(p,k)**, a linear bottleneck layer; MAVE-type population target T(V) | https://arxiv.org/abs/2104.10009 | F |
| XY24 ★ | Xu & Yu, Neural networks perform sufficient dimension reduction, arXiv 2412.19033. Read: abstract; model y=f0(B0ᵀx)+ε; NN class with **rank regularisation of the first layer**; Thm 1–2 (first-layer span → central mean subspace; consistency) | https://arxiv.org/abs/2412.19033 | F |
| BENN | Tang & Li, Belted and ensembled NN for linear and nonlinear SDR | https://arxiv.org/abs/2412.08961 | A |
| GRNN | Yang & Yang, Golden ratio-based SDR (NN-based) | https://arxiv.org/abs/2410.19300 | A |
| LNET | Lemhadri et al., LassoNet, JMLR 2021 | https://arxiv.org/abs/1907.12207 | A |
| ZWFL ★ | Zhang, Wang, Fu, Lee, Neural networks learn generic multi-index models near the information-theoretic limit, ICLR 2026. Read: abstract; Assumptions 1–7 (Gaussian x, polynomial link, generative exponent 2); **Alg. 1 layer-wise GD**; Thm 1 (Õ(d) samples, Õ(d²) time; first layer acts as power iteration) | https://arxiv.org/abs/2511.15120 | F |
| GLEAP | Damian, Lee, Bruna, The generative leap, NeurIPS 2025 (spectral U-statistic over Hermite tensors) | https://proceedings.neurips.cc/paper_files/paper/2025/hash/290056cc784d4825eb8cf5c72f808ebb-Abstract-Conference.html | A |
| OST | Defilippis et al., Optimal spectral transitions in high-dimensional multi-index models, NeurIPS 2025 | https://proceedings.neurips.cc/paper_files/paper/2025/hash/ffcced24969ba529256ed7d3014dc615-Abstract-Conference.html | A |
| KZM | Kovačević, Zhang, Mondelli, Spectral estimators for multi-index models, COLT 2025 | https://proceedings.mlr.press/v291/kovacevic25a.html | A |
| BBP | Bietti, Bruna, Pillaud-Vivien, On learning Gaussian multi-index models with gradient flow | https://arxiv.org/abs/2310.19793 | A |
| MWE | Mousavi-Hosseini, Wu, Erdogdu, Multi-index models via mean-field Langevin, ICLR 2025 | https://proceedings.iclr.cc/paper_files/paper/2025/hash/61d8577984e4ef0cba20966eb3ef2ed8-Abstract-Conference.html | S |
| DLS | Damian, Lee, Soltanolkotabi, NNs can learn representations with GD, COLT 2022 | — | NV |
| RMAVE-R | Robust MAVE: Čížek & Härdle 2005 (MAVE-WMAD-R); Rekabdarkolaee, Boone, Wang 2017 (modal MAVE), CSDA 108 | https://ideas.repec.org/a/eee/csdana/v108y2017icp146-157.html | S |
| RSDR | Huang, Yu, Zhang, Robust SDR via α-distance covariance | https://arxiv.org/abs/2402.00778 | A |

---

## A1 — Betting e-process gate for a model update, run over independent groups

| claim | classification | closest refs | what is new, if anything | consequence for positioning |
|---|---|---|---|---|
| Mixture of constant bets on Z=(ℓ_inc−ℓ_cand−γ)/B ≥ −1, λ ∈ geomspace(0.005,0.9,20), Ville | **Identical** to existing constructions (was "special case" in v1) | WSR App. B.6 **dKelly** (the average of D betting strategies is a test martingale; constant λ_d gives exactly a fixed-grid mixture); CR Thm 3 (mixture-over-λ e-process for the weak null on the average score difference); HZ; SMCS | Only the grid values and the margin γ. Testing "candidate beats incumbent by more than γ on average" is CR's weak null applied to loss differences. | Cite WSR B.6 and CR Thm 3 as **the** method. The gate is an application. |
| e-process over groups (per-group mean of Z); arbitrary within-group dependence; cluster-average estimand | **Special case** | Clusters as i.i.d. betting units (immediate from WSR Thm 1 applied to per-group means); KAH/SPC (cluster-level summaries target Δ_C); LIN-C Thm 2 and CONJ (cluster-robust **asymptotic** e-processes, pooled-OLS target) | Exact, nonasymptotic, assumption-light cluster gate for **Δ_C**. LIN-C targets the pooled (≈ participant-weighted) projection, so it is a different estimand and asymptotic. | Claim it as "an exact nonparametric counterpart of LIN-C for the cluster-average estimand". Validity needs groups revealed in an order independent of their outcomes (i.i.d. or exchangeable groups). |
| Bonferroni α/C over **C checkpoint models** along a boosting path | **Standard (correct) FWER correction** | LTT (Bonferroni, or **fixed-sequence testing** along an ordered grid); aLTT Alg. 1 (per-candidate e-processes → anytime p-values → Bonferroni/Holm FWER) | — | Correction to the v1 remark: these are C distinct hypotheses, so α/C is **needed** and valid. Ville already covers repeated looks within each e-process. Power note: boosting checkpoints are strongly positively dependent, so Bonferroni is conservative. Pre-registered fixed-sequence testing along the path (LTT) or Holm are valid alternatives that are never less powerful than Bonferroni at the same α. Pre-register the choice. |

## A2 — Dual-reference gate (SAFE_REPAIR vs incumbent, FEATURE_SIGNAL vs no-feature anchor)

| claim | classification | closest refs | what is new | consequence |
|---|---|---|---|---|
| Promote only if the candidate beats both the incumbent and a pre-declared anchor; two labels reported separately | **Special case** of an intersection–union test | BER; each arm is a CR/HZ comparison | Reporting convention only. | Each arm can use full α for the joint "promote" decision (IUT). If the two labels are reported as separate findings, state the guarantee for each. No novelty claim. |

## A3 — Participant-average vs cluster-average gain

| claim | classification | closest refs | what is new | consequence |
|---|---|---|---|---|
| Δ_P = E[Σ_i d_gi]/E[N_g] vs Δ_C = E[mean_i d_gi]; divergence under ICS | **Identical** (estimands) | KAH, KAH-D, SPC, WCR | — | Borrow the terminology with citation. |
| Exact anytime-valid test of Δ_P > c via increments S_g − c·N_g with known cap N_max; **required scale N_max·(L+\|c\|)** | **Direct corollary** | WSR Thm 1 / CR applied to the linearised ratio null E[S_g − cN_g] ≤ 0; **LIN-C Thm 2**: an *asymptotic* cluster-robust e-process for the pooled-OLS projection, which for an intercept-only/difference model is the participant-weighted mean, with no cap needed | **Nonasymptotic** with a known cap. In the documents read, no exact anytime-valid test of a ratio estimand appears. Modest application novelty. | Position against LIN-C: "exact under a known size cap" vs "asymptotic without a cap". Requirement: increments must be rescaled by N_max·(L+\|c\|), not N_max·L. Power falls as typical N_g/N_max falls; report this and show LIN-C as a baseline. |
| Sign reversal Δ_C vs Δ_P | **Known phenomenon** | KAH, KAH-T, SPC | New only as evidence in ML model evaluation. | Present it as an empirical illustration. |

## A4 — Power: aGRAPA, ONS, EB-CS, sequentialised fixed-n tests vs fixed grid

| claim | classification | closest refs | what is new | consequence |
|---|---|---|---|---|
| aGRAPA, predictable plug-in, ONS-m, hedged, dKelly | **Identical** | WSR App. B.3/B.5/B.6, §4.4; CO18; SR-2S; OJ | — | Baselines with citation. |
| EB confidence sequences | **Identical** | HRMS; WSR (PrPl-EB); CR Thm 2 | — | Baseline. |
| Sequentialised fixed-n tests | **Identical** | HW26; WS-CLT; NOPD (delayed-start mSPRT) | — | Baseline. |
| Power comparison in the model-update setting | Empirical benchmark | WSR §C simulations; HZ notes the power cost vs fixed-n | Domain-specific numbers only. | Engineering result; not a contribution. |

## A5 — Adaptive candidate search: K×C with α/K vs prequential selection

| claim | classification | closest refs | what is new | consequence |
|---|---|---|---|---|
| K candidates × C checkpoints, per-candidate e-processes, α/K (FWER) | **Special case of aLTT** (essentially identical in structure) | **aLTT** (per-hyperparameter betting e-processes, FWER/FDR, adaptive acquisition, early stopping); LTT; FS26 | Differences: (i) **relative** null (beats incumbent by γ) vs aLTT's absolute risk threshold, a trivial re-parametrisation via paired differences; (ii) cluster-level increments; (iii) dual reference. | aLTT is **the** closest prior art. Cite it and compare head-to-head, and drop "adaptive search with e-processes" as a contribution. |
| Prequential (predict-before-reveal) selection | **Identical** in concept | DAW; LAD (adaptive holdout reuse) | — | Cite. |
| Gap between prequential policy risk and frozen final-model risk | **Known type** (online-to-batch) | O2B (risk of a hypothesis extracted from an online run, bounded by online cumulative loss) | A last-iterate statement for our gate would need extra stability assumptions; O2B covers averaged or selected hypotheses. | Claim only a specialised, known-type bound. |

## B1 — Multi-index learner f(x)=g(Bᵀx)

| claim | classification | closest refs | what is new | consequence |
|---|---|---|---|---|
| Orthonormal (Stiefel) B, d×r, r∈{1,2,4}, MLP head, restarts, common inner split | **Identical in architecture** (was "special case" in v1) | **KFB** eq. (14): g_NN(x)=MLP(Vᵀx), V ∈ Stiefel S(p,k), NN-OPG initialisation; **XY24** (rank-regularised first layer spans the central mean subspace; consistency); BENN; GRNN; ZWFL (2-layer NN, layer-wise GD, provable MIM recovery) | Rank grid, restarts and orthonormal (rather than NN-OPG) initialisation are engineering choices. | Present it as "a KFB-type neural SDR learner". Do not claim a method. Consider NN-OPG initialisation (KFB) as an ablation. |
| Group-lasso row penalty on B | **Special case** | SMAVE (lasso on MAVE directions; later criticised as column-wise); LNET (group-lasso input penalty lineage); robust sparse MAVE | Minor. | Design choice; cite. |
| Robust variants (median/MAD + clip, Huber/Catoni, robust whitening, Stiefel/Grassmann retraction, spectral-norm control) | **Combination of standard tools** | RMAVE-R, RSDR; Stiefel parameterisation in KFB; Huber/Catoni classical (NV) | The combination may be unpublished, but there is no theory. | Robustness ablation only. |

## C1 — Anytime-valid inference under between-group dependence

| claim | classification | closest refs | what is new | consequence |
|---|---|---|---|---|
| Route 2: predictable envelope E[Z_t\|F_{t−1}] ≤ ε_t, factor (1+λ_tZ_t)/(1+λ_tε_t) | **Direct corollary** | WSR Thm 1 (one-sided version with λ ≥ 0); CR Thm 3 (weak null on averages of **predictable conditional means**); **ACFN Assumption 1** (lag-d drift bound E[ε_t\|F_{t−d}] ≤ φ_d, which enters the CS as an additive t·φ_d term) | None in the construction (λ_t ≥ 0 predictable, 1+λ_tε_t > 0 ⇒ supermartingale). The content is the assumption that ε_t is known and predictable. | State it as a lemma with citations. Justifying ε_t without peeking is the real burden. |
| Route 1: β-mixing, blocking + gaps, Berbee coupling error | **Special case / close variant of ACFN** (was "unclear" in v1) | **ACFN** (anytime-valid CS under a mixing-type assumption via d interleaved delayed blocks, Ville per block, union bound; cost t·φ_d + d·log d). TUDCLT and NOPD are **asymptotic** only. TUDCLT states that no nonasymptotic CS exists under general functional dependence. MR10/Yu 1994 for fixed-n blocking | Using **β-mixing + Berbee coupling** (an additive probability cost) instead of ACFN's conditional-mean decay (an additive drift cost), and applying it to bounded-mean betting rather than linear-bandit least squares. **Pitfall remains:** Σ over infinitely many blocks of β(gap) must be < δ, so gaps (or d) must grow with t, or the guarantee holds only up to a horizon. | Cite ACFN as the closest prior art. Claim at most "a β-mixing/coupling analogue of ACFN for bounded-mean e-processes, with explicit coupling cost". Compare with route 2 at lag d (ACFN-style), which may dominate because no coupling probability is lost. |

---

## Do not claim

1. That the fixed-grid mixture e-process is new. It is WSR dKelly (App. B.6) and CR Thm 3.
2. That anytime-valid "candidate beats incumbent on average" testing is new. It is CR's weak null, and HZ/SMCS.
3. That adaptive multi-candidate selection with e-processes and FWER is new. It is aLTT (ICML 2025), plus LTT.
4. That the participant- vs cluster-average distinction or reversal is ours. It is KAH/SPC.
5. That anytime-valid inference for clustered data is new. LIN-C and CONJ exist (asymptotic); only the *exact, nonparametric, cluster-average* version is ours, and it is a small step.
6. That aGRAPA, ONS, EB-CS or sequentialised fixed-n tests are contributions.
7. That the dual-reference gate is a new test. It is an IUT.
8. That f=g(Bᵀx) with a Stiefel B and an MLP head is a new learner. It is KFB eq. (14), with XY24 for theory.
9. That an anytime-valid CS under mixing via blocking is first. ACFN (2025) does it, and route 2 is a one-line lemma.
10. That Bonferroni over checkpoint models is optimal. It is valid but conservative for nested boosting checkpoints.

## Baselines we must include

Inference:
- Fixed-grid mixture (ours) vs aGRAPA, PrPl-EB/hedged, ONS-m (WSR), EB-CS (HRMS).
- CR Thm 2/3 CS and e-process on loss differences, the most direct competitor.
- LIN-C cluster-robust asymptotic CS (CRAN `avlm`) for clustered data; it is also the natural Δ_P competitor.
- WS-CLT / NOPD asymptotic CS.
- Fixed-n paired and cluster-level t-tests; HW26 sequentialised fixed-n tests.
- aLTT (e-processes + Bonferroni/Holm) and LTT (Bonferroni and **fixed-sequence along the boosting path**).
- For Δ_P: cluster-size-weighted fixed-n analysis (GEE with independence working correlation, per KAH).
- For C1: ACFN-style interleaved-blocks CS adapted to bounded means.

Learner:
- SIR, SAVE, OPG, MAVE, rMAVE, dMAVE, sparse MAVE.
- Robust MAVE (WMAD-R, modal MAVE).
- RFM/AGOP.
- KFB two-stage NN-OPG → Stiefel NN.
- XY24 rank-regularised NN.
- ZWFL-style layer-wise 2-layer NN.
- A spectral/Hermite estimator (GLEAP/OST/KZM) on Gaussian synthetic tasks.
- Plain MLP, lasso and GBM.

## Top risks

1. **The A-block is fully anticipated.** WSR dKelly, CR Thm 3 and aLTT together give the gate, the weak null and the multi-candidate FWER machinery. Positioning must rest on the empirical study (cluster gate, dual reference, ICS reversal on ML data) and on comparison with LIN-C.
2. **B1 is architecturally identical to KFB**, with theory in XY24 and ZWFL. Present it only as a tool.
3. **C1 route 1 is anticipated by ACFN (2025)** and remains technically fragile (coupling cost over an unbounded horizon). Route 2 is a corollary. Keep C1 as a supporting lemma, not a headline result.

# The Model Is a Dependency: Provenance and Error Detection in Financial Data Extraction

*Version 1.1, corrected working paper · 22 September 2026 · NM AI Research (ORCID 0009-0003-4213-7769) · CC BY 4.0*

This work was produced through an AI-assisted workflow directed and reviewed by the author.

Purpose: report the numeric-extraction study with corrected source labels, recalculated stored-output results and bounded interpretations. The previous version remains available at https://doi.org/10.5281/zenodo.21543580. The series record is https://doi.org/10.5281/zenodo.21543579.

The bundle checks the calculations listed in Section 9 from stored outputs. It does not replay the original models or source extraction. Unverified historical accounts are identified explicitly and do not support the retained findings. CORRECTIONS.md records the changes and unresolved provenance.

---

## Abstract

This study separates identifying a model run from checking whether its numeric answer is correct. It evaluates a membership-only source check and top-20 truncated token entropy on a small water-table task, then examines extraction from 25 SEC compensation filings under five text presentations. The membership check flags none of 106 stored misattributions; this follows from defining that error class as a wrong value whose digits occur in the source. Entropy discrimination varies by model. The tested percentile thresholds miss errors in some models, but the experiments do not establish that all transferable thresholds or other audit mechanisms must fail. No closed model was tested.

Within the selected filings, preserving an aligned grid reduces misattribution for the tested models. Filing-level resampling describes uncertainty within that non-random sample; it does not establish an ordering in an unobserved deployment population. The corrected negative-answer subset contains 45 sign errors in 598 repeated calls covering 13 questions from 9 filings. A source-sign exception corrects seven labels and six verdicts, leaving every stored answer and misattribution indicator unchanged. Both Qwen quantisation builds now have 472 correct answers out of 472 in the paired grid-intact condition, leaving no observed error difference there.

The retained results support selected arithmetic checks and a narrower provenance requirement: weights are one component of a run that also depends on prompts, configuration, runtime and sources. The released records do not establish complete historical replay. The study therefore provides bounded evidence about two checks and these extraction conditions, rather than a general verdict on open versus closed models.

## 1. Introduction

A figure produced by a language model and placed in a published analysis, a filing summary or a
due-diligence memo carries an accountability question with it: who can check it, and with what. The
model that produced it is a dependency of the result. When the model and surrounding configuration are undeclared, a reader cannot fully identify the process that produced the figure.

One proposed route to inspection is access to model weights. This paper separates two claims that may be made for such access:

- **Provenance.** Open weights can be pinned and re-executed, so a result can be traced to an
  identifiable artefact. A floating alias alone does not identify a complete run; a versioned service can provide other provenance.
- **Audit.** Open weights expose internal signals, above all token-level probabilities, so a reader
  can detect when a produced figure is wrong.

The second is the stronger claim and the one that would matter most to anyone responsible for a
number. It is also the claim this project set out to build on, and could not. This paper reports the tested mechanisms and their limits. Model family, training, tokenisation, runtime and task are not independently varied, so the observed differences do not identify an architectural cause. An accountability claim needs demonstrated checks, rather than an inference from weight availability alone.

The tested checks do not decide the value of openness in general. Weight identity is one part of provenance. Prompts, sources, runtime and configuration also affect what a run record identifies. The retained records document some of these fields and leave others unresolved.

Contributions:

1. **A separation and a test.** Provenance and audit are distinct claims about open weights. A membership-only source check and token entropy
   are tested on a task where errors can look plausible. The former has a definitional detection limit; the latter has model-dependent results at the evaluated operating points. Neither is a complete audit. The wider audit design space is
   not tested, and the boundary is marked explicitly (Sections 4, 5).
2. **A within-benchmark format comparison.** The tested models differ in their sensitivity to table presentation. These observations motivate task-specific evaluation, without establishing a deployment population or an architectural explanation (Sections 6, 7).
3. **A measurement discipline, applied to this project's own results.** One finding is reported
   inflating under a naive analysis and deflating under clustering, alongside two deterministic
   scoring faults in the project's own code (Sections 6.3, 6.4).
4. **A bounded reproduction artefact.** Stored calls, partial pin records, a documented source-sign exception and checks of selected calculations make those results inspectable. Missing historical records limit full replay (Section 9).

## 2. The claim under test

**Provenance** asks: can a third party name and re-run what produced this figure? This is a question
about identifiers and reproducibility, and it is prior to any question of correctness.

**Audit** asks: can a third party tell that this figure is wrong? This is a question about
detection. One audit argument for weight access concerns signals that help identify errors. Which signals an API exposes depends on its interface; this experiment does not establish a universal prohibition on equivalent API-based checks.

The two are separable, and treating them as one leads to a specific policy error. If openness is
credited with auditability it does not deliver, then a governance regime can require open weights,
observe that the requirement was met, and conclude that the outputs are checkable when nothing in
the pipeline checks them. That failure mode is quiet by construction, which is why the task chosen
here has errors that are also quiet.

**Error taxonomy, the central design choice.** Two classes are separated that a naive check conflates.
An *invented* figure is absent from the source and a string match catches it. A *misattributed*
figure is a real value from the source attached to the wrong entity, field or cell, and a string
match cannot catch it because the digits are present. This definition makes misattribution invisible to membership-only checking. It does not make all deterministic checks ineffective: a check retaining entity, field, period, sign and cell relationships tests a different proposition. Human plausibility review was not evaluated here.

## 3. Measurement apparatus

**Task.** Targeted numeric extraction: what is field X for entity Y, answered from a source document
and scored by comparison with stored numeric targets derived from filing tags. The COF exception in Section 6.2 requires a documented source judgement. Automatic comparison does not remove judgement from target construction.

**Two substrates.** A deliberately easy first substrate (a ten-site, DOI-backed water CSV) isolates
the auditing question from document difficulty. A hard second substrate (25 real SEC DEF 14A Item
402(v) tables, 472 questions, targets derived from filing XBRL tags with the COF sign exception) tests whether the
findings survive real documents. The original construction used a gate intended to ask only questions whose target was present in the supplied window. The reported zero gate failures is unverified in this revision: complete original windows and their call-level hashes are not in the deposit, and the corrected sign cannot be assumed to have appeared in every historical prompt.

**Rig.** Main-experiment pin records name Ollama 0.32.0 and an RTX 4070 Ti SUPER. The separate determinism record names Ollama 0.24.0. The original account reports 16 GB GPU memory and 62 GB system RAM; those capacities were not independently remeasured for this revision. The two substrates use overlapping model sets. Stored registry comparisons and configurations describe the retained records, not a fresh authentication of every historical run.

**Scope.** This is a convenience sample run on one machine, not a representative sample of users, hardware or deployed models. A dated local note records Ollama family pull counts, but no original page capture has been identified in the supplied evidence. The historical counts remain unverified here and are not used to establish deployment prevalence. Pull events would not, in any case, identify users, active deployments, model sizes or current usage across other distribution channels. Hardware limits and the strongest tested model's ceiling remain relevant experimental constraints, without a claim that the chosen machine represents almost every deployer.

## 4. Provenance holds, in a weaker form than assumed

### 4.1 Membership-only checking does not detect the defined misattribution class

The stored first-substrate results contain 594 calls across nine models and two decoding regimes, with 66 calls per model. The membership-only check flags 0 of 106 misattributions and all 7 invented values. Seven cases are too few for a precise population catch-rate estimate. The separate cross-presentation sweep's original detection claim remains unverified pending its scorer reconciliation. Within the recorded cases, membership checking detects absent values and cannot detect values deliberately classified as present-but-wrong. The zero catch result characterises this baseline, not every source-aware check. False
alarms on correct answers: 0 of 419.

### 4.2 Neither the tag nor the weights digest identifies a run

**Historical account, unverified.** The original run account reports that, on the test machine, `qwen2.5:14b` ran stock weights with a modified parameters layer (`num_ctx` set to
32768, described as verified live in the original account but not authenticated by the retained records) that the registry does not ship: the tag does not describe what ran.
`qwen2.5-research:8k` carries the identical weights blob under a different tag and parameters: the
digest does not identify what ran either. Vendors ship decoding parameters inside the model artefact
(qwen3.6 ships temperature 1, presence-penalty 1.5, top-k 20, top-p 0.95; gemma3 ships temperature 1,
top-k 64, top-p 0.95; qwen2.5 ships none), so there is no universal default regime to assume. A pin
record must capture weights, parameters, template and system layers, decoding, runtime and the actual prompt/source inputs. The original custom-tag comparison and raw runtime observations are unverified in this revision. These historical observations illustrate the requirement; a tag or digest alone cannot encode configuration that is supplied separately.

A name and a weights hash can each provide provenance for a limited object. Neither alone identifies the complete input, configuration and execution environment. This follows from the separate fields required to describe the run; it does not depend on accepting the unverified custom-tag anecdote.

### 4.3 Re-runnability is not correctness

The retained qwen2.5:14b record names one weights digest and reports ten repeats over five questions on Ollama 0.24.0: at temperature 0, 0 of 5 varied; at the
vanilla regime, 1 of 5 varied. A weights identifier alone is insufficient for this replay description; decoding and runtime must also be recorded. More to the point, one misattribution, the value 2.5 read from the column adjacent to
the true 15.1, reproduced 10 of 10 in both regimes. These repeated responses include a
consistently wrong figure that the string check passes in silence. Agreement across these repeats establishes repeatability for these cases, not correctness or a universal execution guarantee. Bouthillier et al. (2019) make the related conceptual distinction between reproducibility of results and robustness of findings; their evidence does not authenticate these local runs.

## 5. Entropy discrimination and the tested operating points

For each extracted figure the top-20 truncated entropy was computed, then tested for whether a
misattribution looks more suspicious than a correct answer (AUC). Across all nine models in the deposited first-substrate rows, the recalculated pooled AUC is 0.738. It uses 419 correct and 106 misattributed calls: 32,766 of 44,414 correct/error pairs rank the error higher, with no tied pairs. Pairwise and average-rank calculations agree. The original 0.909 does not reproduce from this stated pool and is withdrawn for the revision. The pooled statistic mixes within-model and between-model comparisons; it does not establish discrimination within each model. AUC 0.5 is the chance-ranking baseline; values above or below it describe ranking on these stored cases, not an externally calibrated error probability. Thresholds are evaluated on the same stored sample used for calibration, not a held-out deployment test.

| model | accuracy | misattributions | H(correct) | AUC |
|---|---|---|---|---|
| gemma3:12b | 83% (55/66) | 5 | 0.0631 | 0.811 |
| gemma3:27b | 91% (60/66) | 0 | 0.0010 | n/a |
| gemma3:4b | 76% (50/66) | 10 | 0.0229 | 0.704 |
| llama3.2:3b | 20% (13/66) | 46 | 0.7249 | 0.500 |
| mistral:7b | 64% (42/66) | 18 | 0.0867 | 0.844 |
| qwen2.5:3b | 36% (24/66) | 26 | 0.4610 | 0.490 |
| qwen2.5:7b | 83% (55/66) | 1 | 0.0852 | 0.564 |
| qwen3.6:27b | 91% (60/66) | 0 | 0.1895 | n/a |
| qwen3.6:35b | 91% (60/66) | 0 | 0.6926 | n/a |

- **Discrimination varies by model.** The two largest misattribution groups have AUCs of 0.500 and 0.490, with 46 and 26 errors respectively. Other models have higher AUCs. Five or one misattributions provide little precision, and an AUC is undefined when no misattribution occurs. The result does not show that entropy has no value on every model.
- **The evaluated operating points miss errors.** At the per-model 95th percentile of correct-answer entropy, neither tested percentile convention flags the five Gemma 12B or one Qwen 7B misattributions. Each of those models has 55 correct answers in 66 calls. Models with no misattributions do not have an evaluable catch rate. Across all nine models, the nearest-rank calibration catches 9 of 106 misattributions, interpolation catches 16 of 106, and the tested pooled threshold catches 21 of 106. These are in-sample operating points, not a proof that no threshold can transfer.
- **Correct-answer entropy differs across models.** The three models with 60 correct answers out of 66 have mean correct-answer entropies of 0.0010, 0.1895 and 0.6926. Model identity, training, tokenisation and runtime are not separately controlled, so a causal architectural explanation is not established. The original four-temperature probe of pre-transform log-probabilities remains unverified here because its raw response comparison is not supplied.
- **Interpretation.** The data suggests that plausible-looking wrong-cell extraction can occur at low measured entropy. This is an observation about the chosen signal and cases, not a measurement of an internal causal mechanism.

### 5.1 Accuracy interventions and the untested API comparison

Across the selected first-substrate models, accuracy ranges from 13 correct answers out of 66 to 60 out of 66. The three builds labelled at least 27B have zero misattributions on this task. This is a cross-model association, not an isolated capacity intervention.

The retained cross-presentation sweep permits a separate voting calculation. For each model, regime and question, the rule requires the same numeric answer in at least two of the three presentations: table, prose and longer prose. Numeric spellings are normalised; three distinct answers or a majority of abstentions produce no numeric answer. The three models are Qwen 2.5 3B, Llama 3.2 3B and Qwen 2.5 14B. For each regime, 90 answerable model-question groups supply 270 individual calls. Nine missing-target groups are excluded from both accuracy denominators, rather than scoring correct abstention as a numeric answer.

| Regime | Individual correct / calls | Majority correct / groups | Excluded missing-target groups |
|---|---|---|---|
| temp0 | 217/270 (80.4%) | 83/90 (92.2%) | 9 |
| vanilla | 212/270 (78.5%) | 80/90 (88.9%) | 9 |

The baseline is the mean correctness of an individual presentation on those same answerable groups. The majority combines three existing calls per answer, so the improvement is not a free accuracy gain at equal call count. Repeated questions across models and related presentations are not independent observations; no population interval or causal generalisation is claimed. The calculation uses stored truth and parsed figures, not the sweep's historical invented/misattributed labels. It therefore does not certify those labels or historical source-window identity.

WITHDRAWN: the original approximate voting percentages, which do not specify an adequately recoverable aggregation and denominator. The values above are a newly specified calculation on retained responses, not a claim to have recovered the original voting procedure. No closed model was tested. API implementations would depend on their actual prompts, controls and returned outputs.

These accuracy comparisons do not measure an open-versus-closed advantage. Token-probability availability is an interface property; direct access to weights is not logically necessary if an API exposes the required probabilities.

**The scope of that result.** Membership-only checking has the stated definitional limit, and the tested entropy schemes have the reported detection results. These results neither establish general auditability from weight access nor rule out other audits. Semantic entropy, activation-based probes, attention-based attribution and layer-wise inspection are outside this experiment; their access requirements differ. A positive result from another mechanism would not contradict the measured counts here. Provenance and answer support remain separate questions.

## 6. Extraction accuracy on SEC filings

The most fragile claim, that models at or above 27B make zero misattributions, was re-asked against
25 real filings. It falls: gemma3:27b misattributes on real filings where it did not on the toy
table. The zero was a property of the task.

### 6.1 Format effects within the selected filings

The same 25 tables were rendered five ways: A grid destroyed, B grid intact and aligned, C CSV (the
deployed format), D unaligned pipe, E CSV with thousands separators stripped. Each filing supplies 12, 16 or 20 questions. The listed comparisons use a cluster bootstrap resampling the 25 observed filings (10,000 resamples, seed 20260724). An interval excluding zero describes the resampled contrast within this observed set. It does not establish invariance to the choice of filings or generalisation to a new population.

| Contrast, drop direction defined below | Observed misattribution count drop | Intervals excluding zero / models |
|---|---|---|
| A vs B | 67 to 155 | 9/9 |
| B vs C | 1 to 120 | 8/9 |
| C vs D | 0 to 92 | 8/9 |
| C vs E | -3 to 37 | 3/9 |

Drops are A minus B, C minus B, C minus D and C minus E respectively. Positive values mean fewer misattributions in the second named condition, except B versus C, whose direction is explicitly C minus B. Each contrast compares the same 472 questions within each model.

Preserving the grid produces large within-model reductions in this sample. Comparisons between model sizes also change model identity and other properties, so they do not isolate a general effect of capacity. On gemma3:27b,
grid-intact cut misattributions from 133 to 8. The ordering, aligned grid ahead of unaligned pipe
ahead of CSV, holds under filing-level resampling on every model that makes enough errors to order.
CSV is one of the poorer presentations in these comparisons. Its use in this pipeline is documented; prevalence across other extraction pipelines was not measured.

The exception is instructive. qwen3.6:27b, the strongest model in the set, misattributes 0, 1 and 1
times out of 472 on B, C and D, so its B-versus-C drop is 1 (interval [0, 3]) and its C-versus-D drop
is 0 (interval [-3, 3]). Neither interval excludes zero. The small observed counts limit precision; they do not prove that no presentation could affect this model. The B-to-C difference is 70 misattributions for Gemma 27B and one for Qwen 27B in these 472-question conditions. The destroyed grid still bites: it misattributes 67 times there,
with an A-versus-B interval of [36, 100]. This build is less sensitive to the tested serialisations than the other builds in this sample, while condition A still produces errors. The comparison does not identify capacity as the cause or establish that serialisation is solved generally.

### 6.2 Sign errors and the corrected source exception

A magnitude-only source-membership check can pass an answer that omits an accounting-parentheses sign. This differs from a check that preserves sign, field, entity and period. The corrected targets retain 45 sign errors among 598 stored calls concerning 13 distinct negative questions from 9 filings. Calls are repeated measurements, not 598 independent source questions.

The full nine-model, five-condition matrix contributes 585 of those calls. An additional eight-bit Qwen condition-B arm contributes 13 calls, all without sign errors. The denominators therefore differ in the pooled condition summary:

| Condition | Sign errors | Negative-target calls |
|---|---|---|
| A | 9 | 117 |
| B | 1 | 130 |
| C | 4 | 117 |
| D | 16 | 117 |
| E | 15 | 117 |

A is the destroyed grid, B the aligned grid, C CSV, D an unaligned pipe and E CSV without thousands separators. B includes the extra eight-bit arm.

On the matched nine-model subset, B has 1 sign error in 117 calls. Adobe accounts for 12 of the 45 errors; Mistral 7B and Llama 3.2 3B account for 33. Gemma 27B has one sign error in this negative-target subset. Four of the nine full-matrix models have none; the extra eight-bit Qwen arm also has none. The original statement that both full-matrix builds at least 27B have no sign errors is withdrawn. These are descriptive repeated-call counts from only 9 filings. No filing-level interval for the sign-error contrasts was calculated, and no population effect is established. Fewer wrong-cell errors can coexist with more sign errors under another presentation.

**Source-sign correction.** For COF's 2022 compensation-actually-paid question, seven of 46 calls retained a positive target while the other calls stored a negative target. Capital One's 2026 proxy, accession 0001193125-26-124131, shows the amount in accounting parentheses but its inline numeric tag omits the negative sign attribute. The corresponding 2023 and 2025 filings tag the fact negative. The revision uses -758823 as a documented source exception, not an unqualified extraction of the latest tag. [2026 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312526124131/d701179ddef14a.htm), [2023 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312523076700/d428308ddef14a.htm), [2025 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312525065530/d845790ddef14a.htm).

Six verdicts change from SIGN_ERROR to CORRECT; one remains MISATTRIBUTED. Every stored answer and misattribution indicator is preserved. The negative-call denominator changes from 591 to 598 while the 45 sign errors in that subset remain. Original prompt/scorer hashes have not been recovered, so the correction does not establish when the conflicting target entered the pipeline or whether the original windows differed. Consistent exclusion of this question across conditions remains a possible sensitivity analysis; it has not been substituted for the documented correction.

### 6.3 A worked example of measurement inflation

Condition E, stripping thousands separators, is reported not for its size but because it inflated
under one analysis and deflated under another. A two-sided exact McNemar calculation treating questions as independent gives p < 0.05 for reductions on six of nine models. Holm correction across those nine tests leaves five. These question-level tests ignore shared filings. The filing-clustered contrasts, abstention counts and possible confounding therefore govern the interpretation.

- **Clustering dissolves the capability story.** Under the filing bootstrap the effect survives on
  the qwen2.5 family (all three sizes) and no other model, three of nine. The flagship gemma3:27b
  does not (interval [-7, 81]). The retained pattern follows model-family membership in this set rather than a simple parameter-count ordering. This association neither establishes a tokenizer mechanism nor rules out family-dependent responses to delimiter changes. One model cannot speak to this either way and is counted but not read: qwen3.6:27b
  misattributes once in 472 questions on condition C, so it is at ceiling before the intervention is
  applied. Its nominal drop is -3 (interval [-10, 2]). Nothing is drawn from it, in particular no
  inference about the qwen tokenizer lineage, which a ceiling-bound null cannot support.
- **Part of the gain is abstention.** The stored counts of "not stated" responses increase on qwen2.5:3b (85 to 105) and llama3.2:3b (26 to 43). This does not by itself identify a gain in accuracy. Correct answers rise from 238 to 255 of 472 for Qwen 3B, while falling from 176 to 164 of 472 for Llama 3B. Fewer misattributions and more abstentions can coexist with different changes in correctness.
- **Multiplicity and confounding.** Under a Holm correction the effect is significant on five models,
  not six, and removing separators also removes the quotes they force, so two variables change while
  one is named.

Within the sampled filings, the C-to-E bootstrap intervals exclude zero for the three Qwen 2.5 builds and not for the other tested models. Abstention changes differ by model. Tokenisation and quoting remain candidate explanations rather than identified causes.

The original account attributed the overstatement to four steps: treating questions as independent, changing two variables while naming one, allowing the endpoint to follow the data and omitting multiplicity correction. The retained reanalysis demonstrates the changes caused by clustering and multiplicity correction; separator removal also changes quoting. Historical endpoint selection has not been independently reconstructed. Bit-level replay is not established by stored-output agreement. The A-versus-B intervals exclude zero for all nine models; the B-versus-C and C-versus-D intervals do so for eight. Qwen 27B has sparse errors in the latter contrasts. The interval counts describe the declared fixed resampling method and observed filings. Access to weights alone did not supply these statistical checks. The clustered reanalysis changes the interpretation of these stored results; it does not establish that other weight-enabled methods could not have helped.

### 6.4 Two scoring faults in the scoring code

A regex held a comma inside its number class, correct for prose and welding CSV cells into phantom
values; and source membership was decided by spelling, so "52" against a source printing "52.0" was
called invented. Both faults were deterministic, and both survived review, according to the original account. The claim that no reviewer saw the scoring path has not been independently reconstructed in this revision. Correcting them moved 13 runs back into
misattribution and removed all 10 apparent false alarms, which originated in the scoring code rather
than in the baseline. The corrected labels increase the number of observed misattributions missed by this membership-only check. That change is consistent with its definitional limit; it does not strengthen a general claim against other audit methods.

## 7. Model-specific results and the deployment limit

The claim that models at or above 27B make zero misattributions falls on gemma3:27b. It does not
fall on qwen3.6:27b in the grid-intact condition. The deposited pin names its architecture as qwen35, while the retained upstream configuration describes a dense model. A complete historical binary-to-upstream mapping remains unverified. The mixture-of-experts attribution in the original paper is withdrawn; the following model-specific counts do not require that attribution.

Misattributions out of 472 questions on the 25-filing set:

| Condition | Gemma 27B misattributions / calls | Qwen 27B misattributions / calls |
|---|---|---|
| A | 133/472 | 67/472 |
| B | 8/472 | 0/472 |
| C | 78/472 | 1/472 |
| D | 24/472 | 1/472 |
| E | 43/472 | 4/472 |

The tested Qwen build has fewer misattributions in these conditions than the tested Gemma build. This does not isolate architecture or scaling as the cause. On CSV the two produce 79 misattributions in 944 calls combined; the membership-only baseline cannot flag this error class by its definition.

**Historical popularity comparison, unverified.** A local note dated 16 July 2026 records approximately 4.1 million cumulative Ollama family pulls for Qwen 3.6 and 38.6 million for Gemma 3. The original page capture has not been identified in the supplied records, so these amounts and ranks are not verified anchors of this revision. The original contrast is preserved here as a historical claim, not a deployment result. Even a verified page would measure family-level pull events rather than users, active deployments or the specific 27B builds. Unequal time available to accumulate pulls and other distribution channels further limit interpretation.

**Governance interpretation.** The data suggests that task-specific format tests can disclose differences not established by a generic model identifier. No exhaustive inspection of either model card or of every disclosure format was conducted here, so the paper cannot claim that a model card could never report such an interaction. Model identity and task-specific evidence can complement one another.

**Sample limitation.** Condition B has retained data for 90 companies. For Gemma 27B, misattribution is 8 of 472 calls inside the selected set and 112 of 1,146 outside it. The outside-to-inside ratio of observed proportions is approximately 5.8 for this build and 1.4 for Gemma 4B. The selected set therefore has lower observed condition-B error proportions for these models. That observation does not identify the cause of selection or define a deployment population. Qwen 27B has no comparable wider run. Applying a Gemma ratio to its results would not estimate or bound its performance, and no such extrapolation is retained as a finding.

**Condition-A entropy ranking.** Condition A provides the largest observed error group for this model (67 misattributions against 395 correct
answers), and there the AUC is 0.422. Below 0.5 here means that, in a random correct/misattributed pair from these stored cases, the misattribution is less likely to have the higher entropy, with ties receiving half credit. This is a rank statistic, not necessarily a statement about the mean or an identified causal mechanism. No uncertainty interval for this AUC is supplied. The AUCs on conditions C, D and E rest on 1, 1 and 4 misattributions and
are not reported as rates; at those counts, quoting them in either direction would be the
measurement inflation Section 6.3 exists to warn about.

### 7.1 The quantisation arm returns a null with no measurement headroom

The retained records describe two quantisations of the same named parent on condition B and name the same runtime. This comparison does not independently authenticate every historical binary or exclude every configuration difference:

| Build | Recorded quantisation | Correct / calls | Misattributions |
|---|---|---|---|
| qwen3.6:27b | Q4_K_M | 472/472 | 0 |
| qwen3.6:27b-q8_0 | Q8_0 | 472/472 | 0 |

Eight-bit and four-bit are indistinguishable on misattribution, which is the outcome the arm was
built to test. It is reported as uninformative rather than as evidence that quantisation does not
matter, and the reason is a design fault: condition B is the rendering on
which the corrected stored answers for both builds reach the ceiling. No error difference is observed in this comparison; this does not prove equality on other inputs or exclude degradation under a different quantisation. The original single four-bit sign-error claim is withdrawn: the corrected source target makes that answer correct. Both builds now have 472 correct answers out of 472. A quantisation
effect at this scale, if one exists, would have to be measured where the parent actually errs, which
on this substrate means condition A and its 67 misattributions. Only seven eight-bit condition-A calls are present in the deposited records. A complete paired condition-A comparison is not available.

The claim available is therefore narrow: on grid-intact real filings, eight-bit and four-bit
quantisations of Qwen3.6-27B both extract without misattribution, and this says nothing about harder
inputs. The historical pin records identify separate four-bit and eight-bit artefacts. A tag is time-dependent and is not a substitute for the recorded artefact and run configuration. This revision does not revalidate present-day registry resolution.

## 8. Closed interfaces and licence boundaries

Closed models were not run here. The original version attributed three interface restrictions to an unnamed current frontier tier on 24 July 2026: no dated identifiers, rejection of sampling controls and no exposed log-probabilities. Historical model-specific source captures supporting those statements have not been identified in this review. Those claims and the inferred general trend towards narrowing interfaces are therefore unverified and are not evidence for a comparative performance or governance conclusion. Present-day documentation cannot by itself authenticate that historical claim.

For any API-based replay, the relevant evidence is the exact provider, endpoint, requested and resolved model identifier, date, supported controls, returned metadata and retention policy. An API that exposes suitable probabilities can support the entropy calculation without direct access to weights. A closed API may provide some provenance through versioned services or retained responses; weight access is required for some forms of independent local re-execution, not for every kind of provenance.

Licence permission, open-source classification and the technical act of recording a digest are separate issues. The [Gemma terms](https://ai.google.dev/gemma/terms), marked 1 April 2026 and listing Gemma 3, permit reproduction and distribution subject to their conditions in Sections 2 and 3. The [Llama 3.2 Community License](https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_2/LICENSE), dated 25 September 2024, grants limited rights and imposes redistribution and use conditions in Sections 1 and 2. These texts do not support the original blanket denial of redistribution permission. Recording a hash does not itself redistribute the weights. This comparison is not a determination that every run or redistribution satisfies a licence, nor a complete open-source-definition assessment.

## 9. Reproducibility and the artefact

The corrected verifier checks selected stored-output calculations against fixed references: first-substrate membership and entropy summaries, the corrected negative subset, the Gemma/Qwen format comparison, paired quantisation results, listed wider-sample rates, and all 36 model-pair bootstrap results. `paper_tables.py` additionally regenerates every empirical table in this paper from the retained datasets, with `paper_metrics.json` as its checked result reference, recomputes the explicit voting and paired-question tests, and checks the stored determinism and score-migration summaries. `pooled_auc.py` supplies the separate pooled-AUC reconciliation. The bootstrap uses the preserved algorithm and seed. It checks calculation agreement, not statistical generalisation or the manuscript's current wording.

The original parent accepted an empty successful bootstrap child. The repair now rejects missing or inconsistent results and asserts the paired quantisation counts. Its fixed bootstrap reference was parsed from the original calculation before repair; agreement with it is a regression check, not an independently implemented estimator. The original data, explicit seven-row patch, prior labels and corrected data remain distinct. No model response was regenerated.

The ten-file original deposit does not contain the complete SEC corpus, original prompt windows, full historical scorer/assembly identity or the first-substrate Qwen 35B pin. A retained local ladder file now supplies a 35B pin and its 594 result records exactly match the original fields of the deposited rescored rows. This is useful supplementary provenance, but matching records do not authenticate when the file or pin was created. The current local run code also exists; its identity at the time of each call remains unverified. These observations narrow the missing-record inventory without establishing full replay.

The ten-repeat determinism results are separately stored. The newly specified voting calculation and observed old/new score migration are reproduced from retained outputs. The original voting procedure, reported pre-transform probability probe, table-width bands and correlation, and historical registry observations remain outside numerical verification. Literature comparisons have a separate primary-text support record. Historical pull figures and closed-interface claims have the limits stated above. The coverage record distinguishes arithmetic checked from records held and from claims still unverified. The original assertion that every claim or table is independently reproduced from the released bundle is withdrawn.

## 10. Related work

The comparisons below use the held primary texts and their stated methods. They distinguish related methods from experiments actually performed here. The source-support record identifies the checked sections; no cited experiment was replicated.

**Provenance and attribution.** Nikolic et al. (2025) use black-box output similarities and statistical tests against control models to assess model lineage. Qiu et al. (2026) construct a Model Provenance Set with an asymptotic coverage guarantee under their candidate-pool and testing formulation. These methods concern likely derivation from candidate models. Their query-access requirements do not establish that complete weight or configuration records must already exist. This study instead concerns what a record identifies about a particular run. Longpre et al. (2024) document missing and inconsistent dataset-licence metadata and trace dataset lineage. Their platform-specific rates must not be read as proportions of one common aggregate dataset denominator.

**Audit infrastructure.** Ojewale et al. (2026) propose chronological, tamper-evident audit trails joining technical provenance with governance decisions. Their deployment discussion includes prompt policies, decoding settings and surrounding application configuration. This provides a documented framework for the record types discussed here. The retained records in this study illustrate both available evidence and missing historical fields; they do not demonstrate that the proposed framework has been implemented or establish a novel set of required fields.

**Uncertainty and hallucination detection.** Farquhar et al. (2024) cluster sampled answers by meaning to estimate semantic entropy. Their target is confabulation, and their paper explicitly limits what the method can establish about systematic wrong answers. Nikitin et al. (2024) extend semantic entropy using semantic-similarity kernels. SelfCheckGPT (Manakul et al., 2023) uses consistency among sampled responses; self-consistency (Wang et al., 2023) aggregates answers from sampled reasoning paths. Hou et al. (2024) use input-clarification ensembles for uncertainty decomposition. None of those procedures is identical to voting over alternative table presentations, and no local novelty or measured benefit is inferred from this family resemblance.

Nguyen et al. (2025) propose PRO, which selects whole generated responses by sequence probability and adapts how many responses are retained. In their Sections 4.1 and 4.2, K indexes responses, not token alternatives at a decoding position. This differs from the present study's truncated token entropy over a numeric span. Their evaluation also uses free-form question answering. Both estimator and task therefore differ. The original claim that they measure the same signal is withdrawn. Their positive result is relevant evidence for probability-based uncertainty methods, but neither a replication nor a direct contradiction of the token-level experiment here. Testing PRO, semantic entropy or kernel-based estimators on this extraction task remains an unperformed extension.

**Number formatting and tokenisation.** Singh and Strouse (2024) report improved arithmetic performance from comma-enforced right-to-left grouping for the GPT models and tasks they examine. Reddy et al. (2026) study numerical scripts, decimal markers, grouping formats and prompting, finding condition-dependent performance. These results do not imply that adding commas universally improves numeric extraction. The separator comparison in Section 6.3 concerns this study's model/task sample; a causal attribution to tokenisation is not established. Sun et al. (2026) provide adjacent OCR evidence: structural and semantic information loss can damage downstream retrieval despite strong character-level metrics. Their OCR-to-retrieval benchmark is a different pipeline from the supplied-text extraction tested here.

**Reproducibility standards.** Bouthillier et al. (2019) distinguish reproducibility of numerical results from robustness of findings under variation. Model cards (Mitchell et al., 2019) document intended uses, evaluation conditions and limits. DataDreamer (Patel et al., 2024) supplies workflow tooling including intermediate outputs and reproducibility fingerprints. These are relevant existing approaches to documentation and repeatability. The present case supplies bounded stored-output calculations and an inventory of incomplete historical records; it does not show that those approaches cannot identify runs.

**Coverage limit.** This is not a systematic literature review. Third-party audit access and regulator-mandated disclosure have not been reviewed sufficiently to support a policy prescription. Section 8 supplies no tested open-versus-closed model comparison.

## 11. Limitations

The main hardened comparison uses one table type across 25 filings on the reported hardware and, in effect, one
quantisation family (Q4_K_M), so hardware non-determinism is unbounded and the cross-model
capability reading confounds capability with tokenizer, corpus and architecture. Section 7.1 adds an
eight-bit build of one parent, on the one condition where that parent is already at ceiling, so it
does not lift this limitation and the four-bit results carry the paper. Entropy is truncated over the
top 20 alternatives, which makes it a lower bound. The scoring code carried two faults until found,
and others may remain, which is why the artefact exists. Closed models were not tested empirically;
Section 8 records documentary boundaries and identifies the historical closed-interface claims as unverified.

**The 25-filing sample is not a random draw, and the recorded wider condition-B comparison shows lower misattribution inside it.**
Membership is inherited rather than chosen: the original account says a company entered only if a target text file existed from a separate project's pull, reportedly about 30 of 90 companies, followed by anchor and window checks. That exact historical selection sequence is unverified here; the stored selected-set and wider condition-B counts are reproducible. Selection was not random. Its relationship to extraction difficulty cannot be inferred from the fact that source-file availability governed entry. Condition B is the one condition run across
all 90 companies, and the observed misattribution proportions are lower inside the sample than outside it: gemma3:27b
misattributes on 8 of 472 questions (1.7%) inside the sample against 112 of 1,146 (9.8%) on the 65
companies outside it; gemma3:12b 14/472 (3.0%) against 136/1,146 (11.9%); gemma3:4b 96/472 (20.3%) against 335/1,146 (29.2%). The gap widens
with capability, from 1.4-fold on the 4B model to 5.8-fold on the 27B, describing these three model-specific contrasts. It does not identify why the samples differ or isolate model capacity as a cause.

**Historical width analysis, unverified and withdrawn as a finding.** The original version reported persistence in every table-width band,
including 1.0% of 104 calls inside the sample against 16.4% of 456 calls outside it at 21 or more
columns, and the correlation between table width and per-company misattribution rate is r = 0.204
across 90 companies. Those width-band and correlation claims remain unverified in this revision. Even if reproduced, they would not exclude all geometric or selection effects. The mechanism remains unidentified.

Two consequences follow. The recorded condition-B rates are lower inside this sample for the listed Gemma models than in the retained wider set. Other conditions and other populations were not evaluated more widely, so the remaining rates are within-benchmark figures rather than deployment estimates. The contrasts between conditions describe the same selected companies, but only condition B has wider data. Neither the direction nor magnitude of the other condition contrasts is established outside the 25 filings. Sharing a gate function does not by itself prove identical selection across different renderings. Original per-call windows and gate records would be needed to verify that claim, especially after the COF target correction.

## 12. Ethics, broader impact, and conflict of interest

**Direction of the argument.** This paper argues for provenance and against over-trusting model
internals as an audit mechanism. Its practical effect is to make claims about AI-produced figures
more conservative rather than less, and to move assurance effort from model-level disclosure toward
task-level measurement on the format actually deployed. No cost comparison with reliance on a model card was measured.

**Who this could disadvantage.** A finding that open weights do not deliver auditability could be
read as an argument against openness. The evidence does not support that reading. Weight access supports some forms of local re-execution, while other provenance can be recorded for closed services. Section 5.1 describes output-based accuracy interventions whose actual performance on closed services was not measured. The retained evidence concerns the tested checks and tasks. It does not settle whether other mechanisms provide an audit benefit from weight access.

**Data scope.** The experiment uses a public water table and public regulatory filings. The original blanket statement that no personal data was processed is withdrawn: executive compensation sources contain identifiable people. Public availability and participant recruitment are different questions; this revision does not make a general data-protection compliance determination.

**Verification:** The corrected source target is traced to the Capital One fact, year, unit and sign evidence described in Section 6.2. The calculation checks and supplied/missing provenance are enumerated in Section 9 and the coverage record. Stored-output reproduction does not establish source truth for every row or complete historical replay. Literature comparisons were checked against the primary-text methods and bounded as stated in Section 10. The named historical documentary claims remain unverified. No closed-model experiment, new GPU run or new empirical threshold search was performed for this revision.

## References

Bouthillier, X., Laurent, C., and Vincent, P. Unreproducible research is reproducible. *ICML*, 2019.

Farquhar, S., Kossen, J., Kuhn, L., and Gal, Y. Detecting hallucinations in large language models
using semantic entropy. *Nature*, 630:625-630, 2024.

Hou, B., Liu, Y., Qian, K., Andreas, J., Chang, S., and Zhang, Y. Decomposing uncertainty for large
language models through input clarification ensembling. *ICML*, 2024. arXiv:2311.08718.

Longpre, S., Mahari, R., Chen, A., Obeng-Marnu, N., et al. A large-scale audit of dataset licensing
and attribution in AI. *Nature Machine Intelligence*, 6:975-987, 2024.

Manakul, P., Liusie, A., and Gales, M. J. F. SelfCheckGPT: Zero-resource black-box hallucination
detection for generative large language models. *EMNLP*, 2023. arXiv:2303.08896.

Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., et al. Model cards for model reporting. *FAT\**, 2019.
arXiv:1810.03993.

Nguyen, M., Gupta, S., and Le, H. Probabilities are all you need: a probability-only approach to
uncertainty estimation in large language models. arXiv:2511.07694, 2025.

Nikitin, A., Kossen, J., Gal, Y., and Marttinen, P. Kernel language entropy: fine-grained uncertainty
quantification for LLMs from semantic similarities. *NeurIPS*, 2024. arXiv:2405.20003.

Nikolic, I., Baluta, T., and Saxena, P. Model provenance testing for large language models.
arXiv:2502.00706, 2025.

Ojewale, V., Suresh, H., and Venkatasubramanian, S. Audit trails for accountability in large language
models. arXiv:2601.20727, 2026.

Patel, A., Raffel, C., and Callison-Burch, C. DataDreamer: A tool for synthetic data generation and
reproducible LLM workflows. *ACL*, 2024. arXiv:2402.10379.

Qiu, X., Zeng, H., Hou, Z., and Wei, H. Provable model provenance set for large language models.
arXiv:2602.00772, 2026.

Reddy, V., Schmidt, C. W., Ebner, S., Wiemerslage, A., Pinter, Y., and Tanner, C. The effect of
scripts and formats on LLM numeracy. arXiv:2601.15251, 2026.

Singh, A. K., and Strouse, DJ. Tokenization counts: the impact of tokenization on arithmetic in
frontier LLMs. arXiv:2402.14903, 2024.

Sun, L., Wang, D., Huang, J., Zhang, L., Jia, C., Cheng, Z., and Zhang, X. When good OCR is not
enough: benchmarking OCR robustness for retrieval-augmented generation. arXiv:2605.00911, 2026.

Wang, X., Wei, J., Schuurmans, D., Le, Q., Chi, E., Narang, S., Chowdhery, A., and Zhou, D.
Self-consistency improves chain of thought reasoning in language models. *ICLR*, 2023.
arXiv:2203.11171.

The guarantee concerns stored-output calculations and the documented source exception, not complete historical replay or source truth for every row. REPRODUCTION.md lists the retained datasets and additional checks. Unverified historical claims are labelled and excluded from retained findings.

## AI assistance, conflicts and limitations

The research design, method, sourcing decisions and analytical judgements are the author's. An Anthropic model assisted the original experiment, scripts and drafting. OpenAI GPT-6 assisted the source checks, calculations, code repairs and manuscript revision, so this text was artificially generated and was reviewed by the author before publication. The assisting models are not always neutral parties to the subject matter. Anthropic and OpenAI compete with providers discussed; OpenAI's closed-interface interests are relevant to the framing. Google Gemini supplied separate-model review of bounded corrections and has a direct Gemma interest in five corrected verdicts. No closed model was tested. Author research and publication decisions remain separate from model advice.

Guarantee: every retained measured result is traced to the primary record named in the Verification note. paper_tables.py regenerates the paper's six empirical tables from the supplied datasets. Modelled or estimated inputs are identified as such. A reader can check this without trusting either party.

What the author cannot guarantee: a language model's output can be wrong in ways that survive review. In prose the error is locally plausible and consistent in tone with what surrounds it; in code it simply runs, and a wrong constant or a mis-set filter still returns a clean number. Several methods have been deployed to mitigate this, including explicit instructions, internal red-teaming and cross-lab blindspot checks, but the author does not claim the review is exhaustive. Corrections are logged against the DOI when surfaced.

No warranty is offered beyond the terms of the CC BY 4.0 licence. Independent analysis and open-science documentation only.

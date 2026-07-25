# The Model Is a Dependency: Testing the Audit Case for Open Weights in Finance

*Version 1.0 · NM AI Research (ORCID 0009-0003-4213-7769) · CC BY 4.0 · July 2026*

Every empirical figure below comes from local runs on pinned open-weight models and is reproducible
without the author's word: run `python3 reproduce.py`, which regenerates every table from the stored
per-call outputs and checks it against the value printed here. Section 9 states exactly which prose
figures fall outside that check and how each is instead sourced.

---

## Abstract

Open model weights are advocated on two grounds that are routinely conflated: that they let you say
what you ran, and that they let you check whether what you ran was right. This paper separates the
two and tests the second. The task is numeric extraction from 25 real SEC compensation tables, scored
against each filer's own XBRL tags, where errors are silent. Two audit mechanisms are tested, both of
them ones an open-weight deployment gets for free: a deterministic source-membership check, and
top-20 truncated token entropy. Neither detects the error class that matters. Entropy is at chance exactly where errors
concentrate, has no threshold that transfers between models, and flags none of the errors on any
model above 76% accuracy. The string check catches 0 of 106 misattributions, because a misattributed
figure has its digits in the source. The two methods that do improve accuracy, model capacity and
majority voting over presentations, both run on a closed API, so of the three interventions tested,
the only one requiring open weights is the one that fails. The wider space of audit designs is not
tested, and Section 5.1 states where that leaves the general claim. Provenance survives, in a weaker
form than usually assumed: neither a model tag nor a weights digest identifies what actually ran.
On real filings, preserving table structure reduces misattribution far more than enlarging the model,
and the one model in the set that resists serialisation damage comes from a family with roughly a
tenth the cumulative downloads of the family whose same-size build fails on the deployed format. An
operator choosing on published capability would not learn this from either model card. One finding is
reported inflating under a naive analysis and deflating under clustering, as a worked example of the
measurement discipline these claims require, and the harness is released so that each claim can be
refuted without the author's cooperation.

## 1. Introduction

A figure produced by a language model and placed in a published analysis, a filing summary or a
due-diligence memo carries an accountability question with it: who can check it, and with what. The
model that produced it is a dependency of the result, and in the ordinary case it is undeclared and
unversioned.

The prevailing answer to that question is openness. Publish the weights, and the analysis becomes
inspectable in a way a closed API is not. That answer bundles two distinct claims which behave
differently under test:

- **Provenance.** Open weights can be pinned and re-executed, so a result can be traced to an
  identifiable artefact. A closed model behind a floating alias cannot.
- **Audit.** Open weights expose internal signals, above all token-level probabilities, so a reader
  can detect when a produced figure is wrong.

The second is the stronger claim and the one that would matter most to anyone responsible for a
number. It is also the claim this project set out to build on, and could not. This paper reports that
failure, the evidence that it is architectural rather than an artefact of the setup, and what follows
for accountability regimes that treat open weights as an auditability guarantee.

The failure is not a failure of openness in general. Provenance survives, and survives as the
substantive argument. But it is a narrower good than usually sold, and narrower still than its
advocates assume: on the test machine, neither the model tag nor the weights digest identifies what
ran.

Contributions:

1. **A separation and a test.** Provenance and audit are distinct claims about open weights. The two
   mechanisms an open-weight deployment gets for free, a source-membership check and token entropy,
   are tested on a task where errors are silent, and neither holds. The wider audit design space is
   not tested, and the boundary is marked explicitly (Sections 4, 5).
2. **A deployment finding with governance consequences.** On real filings, structure governs
   extraction accuracy more than scale does, and the model that survives the deployed format comes
   from a far less downloaded family than the one that fails on it (Sections 6, 7).
3. **A measurement discipline, applied to this project's own results.** One finding is reported
   inflating under a naive analysis and deflating under clustering, alongside two deterministic
   scoring faults in the project's own code (Sections 4.5, 6.3).
4. **An artefact that makes refutation cheap.** Full-manifest pins, XBRL-grounded automatic
   labelling, and a one-command reproduction (Section 9).

## 2. The claim under test

**Provenance** asks: can a third party name and re-run what produced this figure? This is a question
about identifiers and reproducibility, and it is prior to any question of correctness.

**Audit** asks: can a third party tell that this figure is wrong? This is a question about
detection. The audit case for open weights rests on internals being informative about error, and it
is the case that would let a reader do something a closed API forbids.

The two are separable, and treating them as one leads to a specific policy error. If openness is
credited with auditability it does not deliver, then a governance regime can require open weights,
observe that the requirement was met, and conclude that the outputs are checkable when nothing in
the pipeline checks them. That failure mode is quiet by construction, which is why the task chosen
here has errors that are also quiet.

**Error taxonomy, the central design choice.** Two classes are separated that a naive check conflates.
An *invented* figure is absent from the source and a string match catches it. A *misattributed*
figure is a real value from the source attached to the wrong entity, field or cell, and a string
match cannot catch it because the digits are present. Misattribution is where deterministic checking
fails, so it is where an internals-based auditor would have to earn its place. It is also the error
class that survives review by a human reading for plausibility, since every digit checks out against
the document.

## 3. Measurement apparatus

**Task.** Targeted numeric extraction: what is field X for entity Y, answered from a source document
and labelled automatically by exact numeric match against that source, so no human judgement enters
scoring.

**Two substrates.** A deliberately easy first substrate (a ten-site, DOI-backed water CSV) isolates
the auditing question from document difficulty. A hard second substrate (25 real SEC DEF 14A Item
402(v) tables, 472 questions, ground truth from each filer's own XBRL tag) tests whether the
findings survive real documents. A fairness gate asks a question only if its answer is literally
present in the window shown; there were 0 gate failures.

**Rig.** Ollama 0.32.0, one RTX 4070 Ti SUPER (16GB) with 62GB RAM. Nine open-weight models, each
verified stock against the registry manifest.

**Scope, stated as a choice rather than an apology.** The population of interest is the models people
can actually run on the hardware they actually have. By Ollama pull counts, four of the five model
families here sit in the top eight most-pulled, so the set approximates the deployed population
rather than a frontier sample. The single most-pulled model of all is a 2024 release, and llama3.2,
the fourth most-pulled family, offers nothing above 3B. The deployed frontier lags the published one
by roughly two years. A finding that holds across the most-pulled families at the sizes a 16GB card
will hold is a finding about what is running in the world. Several effects weaken or vanish
on the one frontier-scale model in the set, and the paper reports exactly where (Sections 6.1, 7). That
boundary sits above the hardware almost every deployer has, and a result that expires once you own a
datacentre is still a result for everyone who does not.

## 4. Provenance holds, in a weaker form than assumed

### 4.1 A deterministic check is blind to the error class that matters

A number-grounding check, asking whether each output figure appears in the source, catches
misattribution at 0 of 106 (0%) on the primary condition, and 0 of the sweep's misattributions on
a three-model cross-presentation check. It catches invention at 7 of 7; the invention counts are too
small to carry a rate and are reported as counts. A correct string check is better at its job,
finding every invented figure, and blind to every misattribution for exactly that reason. False
alarms on correct answers: 0 of 419.

### 4.2 Neither the tag nor the weights digest identifies a run

On the test machine, `qwen2.5:14b` runs stock weights with a modified parameters layer (`num_ctx` set to
32768, verified live) that the registry does not ship: the tag does not describe what ran.
`qwen2.5-research:8k` carries the identical weights blob under a different tag and parameters: the
digest does not identify what ran either. Vendors ship decoding parameters inside the model artefact
(qwen3.6 ships temperature 1, presence-penalty 1.5, top-k 20, top-p 0.95; gemma3 ships temperature 1,
top-k 64, top-p 0.95; qwen2.5 ships none), so there is no universal default regime to assume. A pin
record must capture weights, parameters, template and system layers, decoding, and runtime.

This is the paper's positive claim, and it cuts against a comfortable version of the openness
argument. Citing a model by name is not provenance. Citing a weights hash is not provenance either.

### 4.3 Re-runnability is not correctness

Same pinned weights, ten repeats over five questions: at temperature 0, 0 of 5 varied; at the
vanilla regime, 1 of 5 varied. Pinning weights is necessary and not sufficient, since decoding must
be pinned too. More to the point, one misattribution, the value 2.5 read from the column adjacent to
the true 15.1, reproduced 10 of 10 in both regimes. A bit-reproducible pipeline can emit a
reliably wrong figure that the string check passes in silence. Reproducibility guarantees you can
obtain the same number again. It says nothing about whether that number should be believed, which is
the distinction Bouthillier et al. (2019) draw between reproducing a result and validating one.

## 5. Audit fails: token entropy does not detect misattribution

For each extracted figure the top-20 truncated entropy was computed, then tested for whether a
misattribution looks more suspicious than a correct answer (AUC). Pooled across models the AUC was
0.909 and looked usable. It was a confound: pooling measures differences between models, not
detection within one.

| model | accuracy | misattributions | H(correct) | AUC |
|---|---|---|---|---|
| llama3.2:3b | 20% | 46 | 0.7249 | 0.500 |
| qwen2.5:3b | 36% | 26 | 0.4610 | 0.490 |
| mistral:7b | 64% | 18 | 0.0867 | 0.844 |
| gemma3:4b | 76% | 10 | 0.0229 | 0.704 |
| gemma3:12b | 83% | 5 | 0.0631 | 0.811 |
| qwen2.5:7b | 83% | 1 | 0.0852 | 0.564 |
| gemma3:27b | 91% | 0 | 0.0010 | n/a |
| qwen3.6:27b | 91% | 0 | 0.1895 | n/a |
| qwen3.6:35b | 91% | 0 | 0.6926 | n/a |

- **At chance where it matters.** AUC is 0.500 with 46 errors and 0.490 with 26, and separates only
  where errors are rare. That is the opposite of a usable detector.
- **Nothing caught at a usable operating point.** With a per-model threshold at the 95th percentile
  of that model's correct-answer entropy, it catches 0% of misattributions on every model above 76%
  accuracy, under every percentile convention tried. Summed over the nine models the aggregate catch
  rate is 9 of 106 (8%) under a nearest-rank threshold and 16 of 106 (15%) under an interpolated one;
  abandoning per-model calibration for one pooled threshold gives 21 of 106 (20%). The aggregate
  moves with the convention because it is dominated by the one low-accuracy model, so the per-model
  result leads here, and that one does not move.
- **No cross-model threshold exists.** Entropy on correct answers spans 0.0010 to 0.6926, roughly
  700-fold, at identical 91% accuracy. This is architectural rather than a decoding artefact: Ollama
  returns pre-transform log-probabilities, verified byte-identical at temperatures 0.0, 1.0, 1.5 and
  5.0, so reported entropy is regime-invariant.
- **Mechanism.** Systematic misattribution, reading the adjacent column, is confident. Entropy
  measures uncertainty, not error, and this task separates the two.

### 5.1 The methods that do work are available on a closed API

Model capacity moves accuracy from 20% to 91% on the first substrate, where every model at or above
27B made zero misattributions. Black-box majority voting across three presentations of the same
facts moves individual accuracy from about 73% to 93% at temperature 0, and 71% to 90% at the
vanilla regime. Both methods are black-box. Both run against a closed API without modification.

Of the three interventions tested, the two that work need no access to weights, and the one that
needs weights does not work.

**The scope of that result.** It licenses a narrow claim: on this task, the audit mechanisms an
open-weight deployment gets for free do not detect misattribution, and the mechanisms that do detect
it confer no advantage on open weights, since they run equally well against a closed API. It does not
license the general claim that open weights cannot support an audit. Two mechanisms were tested out
of a much larger design space. Semantic entropy, probes trained on activations, attention-based
attribution and layer-wise inspection all require weights and none are evaluated here; a positive
result from any of them would restore the audit case without disturbing anything reported above. The
defended claim is that the audit argument is not free. It does not follow from access to weights, it
has to be demonstrated by a mechanism that works, and the two mechanisms nearest to hand do not. The
provenance case is untouched either way.

## 6. Determinants of extraction accuracy on real documents

The most fragile claim, that models at or above 27B make zero misattributions, was re-asked against
25 real filings. It falls: gemma3:27b misattributes on real filings where it did not on the toy
table. The zero was a property of the task.

### 6.1 Structure beats scale

The same 25 tables were rendered five ways: A grid destroyed, B grid intact and aligned, C CSV (the
deployed format), D unaligned pipe, E CSV with thousands separators stripped. Because 20 questions
come from each filing and are correlated, every comparison is a cluster bootstrap resampling filings (10,000 resamples, seed 20260724). A 95% interval excluding zero means the effect does not
depend on which filings happen to be in the sample.

| pair | tests | misattribution effect | survives clustering |
|---|---|---|---|
| A vs B | grid destroyed vs intact | 67 to 155 fewer, grid intact | 9 of 9 models |
| B vs C | grid vs CSV | 45 to 120 fewer, grid (8 models); 1 on qwen3.6:27b | 8 of 9 models |
| C vs D | CSV vs unaligned pipe | 26 to 92 fewer, pipe (8 models); 0 on qwen3.6:27b | 8 of 9 models |

Preserving the grid reduces misattribution far more than enlarging the model. On gemma3:27b,
grid-intact cut misattributions from 133 to 8. The ordering, aligned grid ahead of unaligned pipe
ahead of CSV, holds under filing-level resampling on every model that makes enough errors to order.
The deployed CSV format is among the worst presentations tested, which matters because it is the
format most extraction pipelines actually hand the model.

The exception is instructive. qwen3.6:27b, the strongest model in the set, misattributes 0, 1 and 1
times out of 472 on B, C and D, so its B-versus-C drop is 1 (interval [0, 3]) and its C-versus-D drop
is 0 (interval [-3, 3]). Neither clears zero, and neither could: at that error rate no rendering has
room to matter. The serialisation penalty costing the deployed 27B model 70 misattributions costs
this one at most a single question. The destroyed grid still bites: it misattributes 67 times there,
with an A-versus-B interval of [36, 100]. Serialisation is solved by capacity on this
benchmark. Structural loss is not.

### 6.2 A second silent error class: sign errors

Filers print negative values in accounting parentheses, `( 95,281,472 )` for an XBRL -95,281,472.
Dropping the sign yields a figure wrong by twice its magnitude with its meaning reversed, and a
string check passes it. The mechanism is the finding, and it appears only on real documents.

The rate is not the finding, and the base is stated plainly because it is small. Across the full
matrix there are 13 distinct negative questions drawn from 9 filings, each asked of every model in
every condition. That yields 591 model calls of which 45 (8%) drew a sign error. Quoting 591 as a
denominator would inflate 13 questions into a sample, which is the error Section 6.3 documents.

Two features of the distribution matter more than the pooled rate. The errors are concentrated:
one filing (Adobe) accounts for 12 of the 45, two weak models (mistral:7b and llama3.2:3b) account
for 33, and four models including both builds at or above 27B produce none. And the rate is strongly
condition-dependent: 0.8% on the intact grid and 3.4% on CSV, against 13.7% on the unaligned pipe
and 12.8% on bare CSV. That cuts against a simple reading of Section 6.1, because the unaligned pipe
reduces misattribution relative to CSV while roughly quadrupling sign errors. On 13 questions from 9
filings that trade-off is not claimed as an effect, and the filing bootstrap has not been run on it,
since 9 clusters will not support one. It is flagged as the obvious next measurement: the rendering
that best protects against reading the wrong column may be the worst at preserving a minus sign.

### 6.3 A worked example of measurement inflation

Condition E, stripping thousands separators, is reported not for its size but because it inflated
under one analysis and deflated under another. Under a naive per-question test it significantly
reduced misattribution on six of nine models and looked capability-graded. Clustering, an abstention
check and a multiplicity correction dismantled that.

- **Clustering dissolves the capability story.** Under the filing bootstrap the effect survives on
  the qwen2.5 family (all three sizes) and no other model, three of nine. The flagship gemma3:27b
  does not (interval [-7, 81]). It tracks the tokenizer family rather than the parameter count, which
  also retires the delimiter-collision mechanism initially favoured, since that would act on every
  family. One model cannot speak to this either way and is counted but not read: qwen3.6:27b
  misattributes once in 472 questions on condition C, so it is at ceiling before the intervention is
  applied. Its nominal drop is -3 (interval [-10, 2]). Nothing is drawn from it, in particular no
  inference about the qwen tokenizer lineage, which a ceiling-bound null cannot support.
- **Part of the gain is abstention.** Stripping separators significantly raised "not stated"
  responses on qwen2.5:3b (85 to 105) and llama3.2:3b (26 to 43). The model is not more accurate. It
  is more often declining to answer.
- **Multiplicity and confounding.** Under a Holm correction the effect is significant on five models,
  not six, and removing separators also removes the quotes they force, so two variables change while
  one is named.

The surviving claim, stated modestly: in the qwen2.5 tokenizer family only, stripping separators
reduces misattribution on this task, partly via abstention, with an unresolved and confounded
mechanism.

A fully deterministic, bit-reproducible result was overstated through four routine steps: clustering
the wrong unit, changing two variables while naming one, letting the endpoint follow the data, and
skipping the multiplicity correction. Nothing exotic went wrong. Section 6.1's effects, large and
pervasive, survive the same test on eight of nine models, failing only where too few errors remain to
order. The clustered analysis discriminates between the two, which is what it should do. No amount of
open weights would have caught the overstatement; clustered statistics did.

### 6.4 Two scoring faults in the scoring code

A regex held a comma inside its number class, correct for prose and welding CSV cells into phantom
values; and source membership was decided by spelling, so "52" against a source printing "52.0" was
called invented. Both faults were deterministic, and both survived review, because the scoring path
was never in front of a reviewer, only its outputs. Correcting them moved 13 runs back into
misattribution and removed all 10 apparent false alarms, which originated in the scoring code rather
than in the baseline. The corrected baseline is blinder to misattribution, not less, so the
correction strengthened the claim it was testing.

## 7. The deployment denominator

The claim that models at or above 27B make zero misattributions falls on gemma3:27b. It does not
fall on qwen3.6:27b, the mixture-of-experts model in the same size band, and the shape of that
difference is the accountability finding.

Misattributions out of 472 questions on the 25-filing set:

| condition | gemma3:27b | qwen3.6:27b |
|---|---|---|
| A grid destroyed | 133 (28%) | 67 (14%) |
| B grid intact | 8 (2%) | 0 |
| C CSV (deployed) | 78 (17%) | 1 (0.2%) |
| D unaligned pipe | 24 (5%) | 1 (0.2%) |
| E CSV, separators stripped | 43 (9%) | 4 (0.8%) |

Read as a capability result, this says that scaling to a frontier mixture-of-experts model removes
the serialisation penalty and halves, without removing, the cost of losing the grid.

Read as a deployment result, it says something less comfortable, though the available deployment
measure is weaker than the reading it invites, so its limits are stated before it is used. On
the Ollama library ranked by cumulative pulls (retrieved 2026-07-16), the qwen3.6 family sits at
rank 33 with about 4.1M pulls, against gemma3 at rank 5 with 38.6M. The model whose 27B build keeps the claim belongs to the less-pulled family by roughly nine to one, and the one whose 27B build breaks it belongs to a family with nearly ten times the downloads.

Three limits on that comparison, all recorded in the source and none of them removable with this
data. Pull counts are cumulative rather than current, so they measure age multiplied by
popularity: qwen3.6's 4.1M accrued over weeks, gemma3's 38.6M over a much longer period, and a
newer model can have a higher current rate and a lower total. Pulls are download events, not users: mirrors, CI and container rebuilds all count. And counts are per family, not per tag,
so neither figure is the download count of the 27B build specifically, which is the build actually
tested. Neither model is therefore claimed to be more or less *run* than the other, which is the
claim this paragraph would most like to make and the one the data cannot support.

The surviving claim is weaker and still sufficient: a model whose family has an order of magnitude more
cumulative reach fails on the deployed format, and the model that resists it comes from a family
with far less. On the deployed CSV alone the two produce 79 misattributions between them, and the
deterministic string check passes every one, because by construction the digits are in the source
filing (Section 4.1).

This is where the governance consequence lands. An operator choosing between these two models on
published capability would not learn any of it from either model card, because the difference is not
a capability difference in the sense a card reports. It is an interaction between the model and the
serialisation its pipeline happens to use, and it is invisible to the check most pipelines run. A
disclosure regime built around model-level capability reporting cannot surface it. A regime built
around task-level measurement on the deployed format can, and that is a different and less
convenient requirement.

**Ceiling caveat, and it bears on every number above.** The 25-filing benchmark is easier than the
universe it is drawn from (Section 11). On condition B, the one condition with wide data, gemma3:27b
misattributes on 1.7% of questions inside the sample and 9.8% outside it, and the gap widens with
capability: 1.4-fold on the 4B model, 5.8-fold on the 27B. An easy sample flatters strong models
most, because they reach ceiling on it. qwen3.6:27b has no wide run, so there is no way to bound how much of
its 0, 1, 1 and 4 is the model and how much is the sample. For illustration only, applying
gemma3:27b's ratio would put its condition-C rate near 1% rather than 0.2%: still the best in the
set, no longer describable as immune. These counts are a floor on its error rate under favourable
sampling, not a deployment figure. The ordering against gemma3:27b is the durable part. The absolute
values are not.

**Entropy does not audit this model either, and points the wrong way.** Condition A is the only
rendering with enough errors to support a detection statistic (67 misattributions against 395 correct
answers), and there the AUC is 0.422. Below 0.5 means misattributions carry lower entropy than
correct answers: on average the model is more confident reading the wrong column than the right one.
That is the Section 5 mechanism, reproduced on the strongest model in the set and on real documents
rather than on a toy table. The AUCs on conditions C, D and E rest on 1, 1 and 4 misattributions and
are not reported as rates; at those counts, quoting them in either direction would be the
measurement inflation Section 6.3 exists to warn about.

### 7.1 The quantisation arm returns a null with no measurement headroom

Holding the parent fixed and varying only bit depth, on condition B and the same pinned runtime:

| build | size | accuracy | misattributions |
|---|---|---|---|
| qwen3.6:27b (q4_K_M) | 17.4GB | 99.8% (471/472) | 0 |
| qwen3.6:27b-q8_0 | 30.0GB | 100% (472/472) | 0 |

Eight-bit and four-bit are indistinguishable on misattribution, which is the outcome the arm was
built to test. It is reported as uninformative rather than as evidence that quantisation does not
matter, and the reason is a design fault: condition B is the rendering on
which this parent already scores at ceiling, so the comparison had no room to show a difference in
either direction. The single four-bit error is a sign error, not a misattribution. A quantisation
effect at this scale, if one exists, would have to be measured where the parent actually errs, which
on this substrate means condition A and its 67 misattributions. That run has not been completed.

The claim available is therefore narrow: on grid-intact real filings, eight-bit and four-bit
quantisations of Qwen3.6-27B both extract without misattribution, and this says nothing about harder
inputs. The arm nonetheless paid for itself before it ran, in the registry check of Section 4.2. The
bare tag `qwen3.6:27b` resolves to the four-bit build by an undeclared default, so the two rows of
this table are two artefacts that a citation of the tag alone would not distinguish.

## 8. The closed side, and why it is documentary

Closed models were not run here. The claim made about them concerns their published interfaces,
which any reader can check without spending a token, and which is dated because it will rot.

**Verified against vendor documentation on 2026-07-24, scoped to the current frontier tier because that scope carries the argument:**

- **Identifier.** Current frontier model identifiers carry no dated snapshot variant, and the
  documentation instructs callers never to append a date suffix. There is no stable string to cite.
  This is a property of the frontier line rather than of closed models generally: dated snapshots
  persist elsewhere in the same catalogue, on current smaller models and on the previous generation.
  Older dated snapshots have been retired and now return 404, which is the failure mode a citation
  eventually meets.
- **Decoding.** On the current frontier tier the sampling parameters (temperature, top-p, top-k) are
  rejected with HTTP 400. The determinism regime measured in Section 4.3 cannot be requested at
  all. The previous generation still accepts them, so this is a recent and continuing narrowing
  rather than a fixed property of closed provision.
- **Internals.** No log-probabilities are exposed, so the entropy measurement of Section 5 cannot be
  attempted, whether or not it would have worked.

The direction of travel is what matters for a governance reader. The interface is narrowing, and it
is narrowing on exactly the parameters that a reproducibility claim would need.

**The provenance mechanism has a licence precondition that is easy to miss.** Citing a weights digest
requires a licence permitting redistribution and inspection. Apache-2.0 and MIT qualify. The Gemma
and Llama community licences do not, so "open weights" is not "open source", and the distinction is
central for anyone writing openness into a requirement. It is stated here because the cleanest
scaling ladder in this study runs under a restricted licence.

## 9. Reproducibility and the artefact

The release includes a one-command reproduction script, every model pinned by full manifest (weights,
parameters, template, system, decoding, runtime), automatic XBRL-grounded labelling, and the public
substrates. Every table in this paper regenerates from stored per-call outputs, and the clustered
analyses resample filings with a fixed seed.

Because two scoring faults in this project's own code survived review and were found only by
re-scoring, the artefact rather than the author's assurance is the control.

**The boundary of that check, stated so the guarantee is not over-read.** `reproduce.py` verifies
every table. It does not verify five sets of figures that appear only in prose, each sourced
differently. The ten-repeat determinism test and the misattribution that reproduced 10 of 10
(Section 4.3) come from a separate stored run, `determinism.json`. The majority-voting accuracies
(Section 5.1) and the invention count of 7 of 7 (Section 4.1) come from the first substrate's sweep
rather than the hardened matrix. The width-band rates and the correlation r = 0.204 (Section 11) are
computed over the 90-company wide run. The deployment figures (Section 7) are a dated third-party
retrieval, not a local run, and the interface claims (Section 8) are documentary. A reader auditing
this paper should treat the table figures as machine-checked and these five as separately sourced.

**A correction to this record, and how it was found.** The first release of this paper gave the
aggregate catch rate in Section 5 as 23 of 106 (22%). That figure does not regenerate from the
released data under any percentile convention tried, and the corrected figures now stand in its
place. The same computation run against the pre-correction verdicts returns 20 of 93, which is also
22%, so the number probably survived the re-scoring described in Section 6.4, which moved the
denominator from 93 to 106, without being recomputed against it. It was a prose figure sitting
outside the set `reproduce.py` checked and outside the five prose-only sets named above, which is
precisely the gap this paper is about; it is now checked by the script. Nothing in the argument
turns on it, because the paper leads on the per-model result and that is unchanged.

Subject to that boundary, a third party can reproduce or refute each claim without the author's
cooperation.

## 10. Related work

**Provenance and attribution.** The claim that a model tag does not identify a run has a formal
counterpart in work that tries to establish lineage from behaviour. Nikolic et al. (2025) detect
whether one model derives from another using black-box output statistics, and Qiu et al. (2026)
construct a provenance set with a coverage guarantee rather than a heuristic fingerprint match. Both
answer a question this paper does not: *which upstream model is this descended from.* The question
here is narrower and more mundane, namely whether the artefact you ran can be named at all, and
Section 4.2 shows it cannot be from the tag or the digest alone. The two are complementary: lineage
attribution assumes you can identify the candidate artefacts, which is the step found missing here. The same gap appears
one level up in training data, where Longpre et al. (2024) audit 1,800 datasets and report licence
omission above 70% and error above 50%.

**Audit infrastructure.** Ojewale et al. (2026) propose LLM audit trails as a tamper-evident ledger
linking technical provenance to governance records, explicitly going beyond model cards and
datasheets. That is the constructive counterpart to the negative finding here, and the two meet at
Section 7: a model-card-shaped disclosure cannot surface a model-format interaction, and their work
specifies the record that could. The contribution to that programme is empirical rather than
architectural, namely evidence about which fields such a record has to carry (parameters, template,
decoding, runtime) for the entry to identify anything.

**Uncertainty and hallucination detection, and the limits of this result.** Semantic entropy (Farquhar,
Kuhn et al., 2024) is itself premised on raw token entropy being inadequate and clusters over
meanings instead; Kernel Language Entropy (Nikitin et al., 2024) generalises it through semantic
similarity kernels; SelfCheckGPT (Manakul et al., 2023) and self-consistency (Wang et al., 2023) are
sampling-based; Hou et al. (2024) decompose uncertainty into aleatoric and epistemic parts by
ensembling input clarifications. The black-box majority vote used here is an instance of that family,
and no novelty is claimed for it.

The closest work to the experimental object here, and the one that most constrains what may be
concluded, is Nguyen et al. (2025), which estimates predictive entropy from the response's top-K token
probabilities with an adaptive K and reports gains over more expensive baselines. That is the same
signal measured here, and a positive result where this one is negative, so the difference is worth
stating precisely rather than eliding. They evaluate free-form question answering, where the target
is a hallucinated answer and uncertainty is aggregated over whole responses; this paper evaluates
targeted numeric extraction, where the target is a *misattributed* value copied correctly from the
wrong cell. The Section 5 mechanism explains why the two can both hold: reading the adjacent column
is a confident error, so it does not raise the entropy those methods read. This is therefore not a
claim that top-K probability signals fail at uncertainty estimation. They fail at this error class,
and that error class is the one a silent extraction fault produces. Establishing whether an
adaptive-K or kernel-based estimator recovers on misattribution is a direct and worthwhile extension
of this benchmark, and it has not been run.

**Number formatting and tokenisation.** Commas change number tokenisation and help arithmetic (Singh
and Strouse, 2024; Reddy et al., 2026). The separator result here runs the opposite way for
*extraction*, which is the interesting wrinkle, though Section 6.3 shows it deflates to a single
family, so it is reported as a worked example rather than a headline. Table-serialisation sensitivity is known from
the tabular-LLM literature, and the adjacent finding that document rendering quality degrades
downstream retrieval is established for OCR (Sun et al., 2026); the structural result here quantifies
the effect against XBRL ground truth and under clustering.

**Reproducibility standards.** Against reporting checklists and reproducible-workflow tooling (model
cards, Mitchell et al. 2019; DataDreamer, Patel et al. 2024), the unit of analysis here is a claim in
a deliverable rather than an ML pipeline, and the evidence shows that neither the tag nor the weights
digest identifies a run.

**One gap remains in this section.** The provenance, audit-trail and uncertainty-estimation
literatures are engaged above. The third-party audit-access and regulator-mandated-disclosure
literature is not, and it bears on Section 8's argument about what a governance regime can require.
That gap is marked rather than gestured at.

## 11. Limitations

The hardened task is one table type across 25 filings, on one box, one GPU, and in effect one
quantisation family (Q4_K_M), so hardware non-determinism is unbounded and the cross-model
capability reading confounds capability with tokenizer, corpus and architecture. Section 7.1 adds an
eight-bit build of one parent, on the one condition where that parent is already at ceiling, so it
does not lift this limitation and the four-bit results carry the paper. Entropy is truncated over the
top 20 alternatives, which makes it a lower bound. The scoring code carried two faults until found,
and others may remain, which is why the artefact exists. Closed models were not tested empirically;
the closed-side argument in Section 8 is documentary and dated.

**The 25-filing sample is not a random draw, and it is easier than the universe it comes from.**
Membership is inherited rather than chosen: a company enters only if a target text file exists for
it from a separate project's pull, which covered about 30 of the 90 companies with usable XBRL, and
the anchor and window checks trim that to 25. The selection criterion is unrelated to extraction
difficulty, and it is not neutral with respect to it. Condition B is the one condition run across
all 90 companies, and there the sample is markedly easier than the remainder: gemma3:27b
misattributes on 8 of 472 questions (1.7%) inside the sample against 112 of 1,146 (9.8%) on the 65
companies outside it; gemma3:12b 3.0% against 11.9%; gemma3:4b 20.3% against 29.2%. The gap widens
with capability, from 1.4-fold on the 4B model to 5.8-fold on the 27B, which is what an easy sample
does, since stronger models reach ceiling on it and the ceiling conceals their errors.

The difference cannot be attributed to table geometry. It persists in every table-width band,
including 1.0% of 104 calls inside the sample against 16.4% of 456 calls outside it at 21 or more
columns, and the correlation between table width and per-company misattribution rate is r = 0.204
across 90 companies. The mechanism is unidentified and reported as such.

Two consequences follow. Absolute misattribution rates in this paper understate what these models do
on a wider draw from the same universe, so they should be read as within-benchmark figures rather
than deployment rates. The contrasts between conditions are computed within the same companies for
every model, so their direction is unaffected, but only condition B has wide data, so there is no way
to verify that the magnitude of the A-versus-B-versus-C ordering generalises beyond the 25. The fairness
gate is not implicated: conditions A to E import the same gate function, so it cannot select
differentially between them.

## 12. Ethics, broader impact, and conflict of interest

**Direction of the argument.** This paper argues for provenance and against over-trusting model
internals as an audit mechanism. Its practical effect is to make claims about AI-produced figures
more conservative rather than less, and to move assurance effort from model-level disclosure toward
task-level measurement on the format actually deployed. That is the more expensive direction for
anyone currently relying on a model card.

**Who this could disadvantage.** A finding that open weights do not deliver auditability could be
read as an argument against openness. The evidence does not support that reading: provenance requires
open weights, and Section 5.1 shows the audit methods that work
are available to everyone precisely because they are black-box. The claim is that one specific
argument for openness is unsupported, not that openness is unwarranted.

**No human subjects.** All documents are public regulatory filings. No personal data was processed.
Executive compensation figures are published by the filers under SEC requirement.

**Conflict of interest, stated fully because it is unusual.** Drafting of this paper was assisted by
a closed frontier model made by Anthropic. That is the comparator class the work argues against, and
Anthropic is a subject of the author's wider portfolio. Two specific exposures follow. First, the
verification of the closed-side interface claims in Section 8 was itself performed with assistance
from a model made by one of the vendors those claims describe, so that section carries a
self-referential dependency and a reader should check it directly against vendor documentation
rather than take it on the author's word. Second, the author is not a neutral party on open versus
closed, and
the specification is written to apply to either and to be checkable by a third party for that reason.

Every empirical claim in Sections 4 to 7 comes from local runs on pinned open-weight models and is
reproducible from the released artefact without the author's cooperation. That separation is the
point: the parts of this paper that depend on the author's good faith are the framing and the
documentary section, and both are marked.

## References

Bouthillier, X., Laurent, C., and Vincent, P. Unreproducible research is reproducible. *ICML*, 2019.

Farquhar, S., Kuhn, L., Kirchhof, M., and Gal, Y. Detecting hallucinations in large language models
using semantic entropy. *Nature*, 630:625–630, 2024.

Hou, B., Liu, Y., Qian, K., Andreas, J., Chang, S., and Zhang, Y. Decomposing uncertainty for large
language models through input clarification ensembling. *ICML*, 2024. arXiv:2311.08718.

Longpre, S., Mahari, R., Chen, A., Obeng-Marnu, N., et al. A large-scale audit of dataset licensing
and attribution in AI. *Nature Machine Intelligence*, 6:975–987, 2024.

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

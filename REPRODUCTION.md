# Model Dependency: corrected stored-output calculations

*This work was produced through an AI-assisted workflow directed and reviewed
by the author.*

Purpose: specify the stored-output calculations supplied with version 1.1 of *The Model Is a Dependency*. This is not a complete historical model-run package.

Python's standard library is sufficient. No model, GPU or network access is used.

```sh
python3 -B reproduce.py
python3 -B pooled_auc.py
python3 -B paper_tables.py --check
```

The first command verifies input digests, then checks the following stored-output calculations against fixed reference values:

| Calculation | Coverage |
|---|---|
| First-substrate membership check | Caught misattributions, false alarms and correct-answer denominator |
| First-substrate entropy | Listed per-model accuracy, misattribution count, mean correct-answer entropy, available AUC and aggregate catch counts under three calibration conventions |
| Negative-answer subset | Questions, filings, calls, sign-error counts, each condition's denominator and error count, and the largest filing contribution |
| Hardened model comparison | Gemma and Qwen misattribution counts in the five listed conditions |
| Quantisation comparison | Both builds' correct-answer and misattribution counts on the paired condition-B subset |
| Wider condition-B comparison | Listed Gemma inside/outside misattribution rates |
| Filing bootstrap | All model-pair drops, both interval endpoints, exclusion-of-zero flags, seed, resample count and filing count in the complete fixed reference |

The second command recalculates pooled entropy AUC using pair counting and average ranks and requires agreement with the correction reference. It reports class and pair denominators.

A pass means these checks agree with the supplied revision reference. It does not certify every table or prose statement in the original paper. It does not re-extract source truth, recover historical prompts, establish complete model identity, validate documentary claims, or prove that the statistical design generalises beyond the observed sample. The first substrate is a water table; the hardened substrate uses SEC filings. No closed model was tested.

`bootstrap_expected.json` contains the complete result parsed from the original fixed-seed bootstrap calculation before code edits. The correction preserves every stored misattribution indicator, which is the outcome used by that calculation. The resampling algorithm is unchanged. This comparison detects missing or changed results; it is not an independent estimator of the same statistical quantity.

The JSON result is compared as a complete contract, including types, keys and values. Empty, malformed, incomplete or different output, unexpected stderr, a non-zero child status and an execution timeout fail verification. The child uses a fixed seed and resample count when invoked by the parent. A reference or data digest mismatch also fails. These checks are not tamper-proof against an actor who edits both the checker and its reference.

The original raw calls remain in `hard_results.original.jsonl`. The revised calls are in `hard_results.corrected.jsonl`. To reconstruct the corrected bytes into a new filename:

```sh
python3 -B apply_correction.py hard_results.original.jsonl reconstructed.jsonl
```

The correction command refuses existing output paths, previously corrected input and input or patch digest drift. `COF_LABEL_PATCH.json` is the unchanged, reviewed proposal record; its historical pending-state field is not the current integration status. `CORRECTIONS.md` records the integrated changes. Changed rows retain the earlier label metadata and point to their original row identities. Their `rendered` fields remain historical, superseded gate metadata. They are not corrected representations of a recovered historical prompt.


## Supplementary paper calculations

`paper_tables.py` verifies input identities, checks that every retained ladder result matches the original fields of the deposited rescored records, and recalculates the paper's six empirical tables. `paper_metrics.json` is the frozen numerical reference, not the underlying input dataset. The script also reports the newly specified voting calculation, paired-question tests, determinism record, old/new score migration, first-substrate false alarms, condition-A Qwen AUC and incomplete eight-bit condition-A count.

Voting groups the three presentations within model, regime and question. A numeric value needs at least two votes; abstention majorities and three different answers yield no numeric answer. Comma-stripped decimal values are compared numerically. Missing-target controls are excluded from both individual-call and majority denominators. The individual baseline is average call correctness on those same answerable groups. The majority uses three calls per answer. This is a new explicit summary of stored responses, not recovery of the original voting algorithm.

The paired test uses each question's C/E misattribution flags and the exact two-sided binomial form of McNemar's test. Holm correction covers the nine model tests. These diagnostics treat questions as independent, although questions share filings; the paper therefore gives priority to its separately supplied filing-bootstrap analysis. No population significance claim follows from the unclustered diagnostics.

The script prints Markdown tables by default or the full metric object with `--json`. `--check` requires agreement in structure, types and values with the metric reference. A changed input digest or missing, malformed or different reference causes a non-zero exit. These controls cannot prevent coordinated editing of code and references.

To print the empirical paper tables:

```sh
python3 -B paper_tables.py
```

VERIFICATION: the original data, label patch and corrected data are separate. The empirical tables and supplementary summaries are derived from the listed retained inputs. Source truth, complete historical replay, the old voting procedure, width analyses and documentary anecdotes are not certified by arithmetic agreement.

The guarantee concerns stored-output calculations and the documented source exception, not complete historical replay or source truth for every row. REPRODUCTION.md lists the retained datasets and additional checks. Unverified historical claims are labelled and excluded from retained findings.

## AI assistance, conflicts and limitations

The research design, method, sourcing decisions and analytical judgements are the author's. An Anthropic model assisted the original experiment, scripts and drafting. OpenAI GPT-6 assisted the source checks, calculations, code repairs and manuscript revision, so this text was artificially generated and was reviewed by the author before publication. The assisting models are not always neutral parties to the subject matter. Anthropic and OpenAI compete with providers discussed; OpenAI's closed-interface interests are relevant to the framing. Google Gemini supplied separate-model review of bounded corrections and has a direct Gemma interest in five corrected verdicts. No closed model was tested. Author research and publication decisions remain separate from model advice.

Guarantee: every retained measured result is traced to the primary record named in the Verification note. paper_tables.py regenerates the paper's six empirical tables from the supplied datasets. Modelled or estimated inputs are identified as such. A reader can check this without trusting either party.

What the author cannot guarantee: a language model's output can be wrong in ways that survive review. In prose the error is locally plausible and consistent in tone with what surrounds it; in code it simply runs, and a wrong constant or a mis-set filter still returns a clean number. Several methods have been deployed to mitigate this, including explicit instructions, internal red-teaming and cross-lab blindspot checks, but the author does not claim the review is exhaustive. Corrections are logged against the DOI when surfaced.

No warranty is offered beyond the terms of the CC BY 4.0 licence. Independent analysis and open-science documentation only.

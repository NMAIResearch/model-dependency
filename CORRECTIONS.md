# Corrections to The Model Is a Dependency

*This work was produced through an AI-assisted workflow directed and reviewed
by the author.*

Purpose: identify the substantive changes in version 1.1 of the paper and its reproducible bundle. The original version 1.0 and every stored model answer remain preserved.

Capital One's [2026 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312526124131/d701179ddef14a.htm), accession 0001193125-26-124131, displays the 2022 PEO compensation-actually-paid value in accounting parentheses. Its inline numeric tag for `ecd:PeoActuallyPaidCompAmt`, context `P01_01_2022To12_31_2022`, omits the negative sign attribute. The same fact is tagged negative in the [2023 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312523076700/d428308ddef14a.htm) and [2025 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312525065530/d845790ddef14a.htm). The correction uses -758823 as a documented source exception. It is not an unqualified extraction of the latest numeric tag.

Seven of the 46 stored calls for this one question retained the positive target. The corrected version changes their truth value and negative flag. Six negative answers change from `SIGN_ERROR` to `CORRECT`; the seventh call remains `MISATTRIBUTED`. Every answer and parsed answer is unchanged. The other 25,155 of 25,162 raw lines are byte-identical. The original data, explicit patch and original label metadata remain supplied.

The negative-answer subset changes from 591 calls to 598 calls. It still contains 45 sign errors, 13 distinct questions and 9 filings. The small number of questions and filings limits interpretation of the repeated-call rates.

| Condition | Sign errors | Corrected calls |
|---|---:|---:|
| A | 9 | 117 |
| B | 1 | 130 |
| C | 4 | 117 |
| D | 16 | 117 |
| E | 15 | 117 |

The paired four-bit Qwen condition-B result changes from 471 correct answers out of 472 to 472 out of 472. The eight-bit arm remains 472 out of 472. WITHDRAWN for this revision: the historical claim that the four-bit arm made a single sign error. That judgement depended on the erroneous positive target. No conclusion about quantisation on harder tasks follows from both arms reaching the ceiling here.

Every per-row misattribution indicator is unchanged. The fixed-seed bootstrap therefore returns the same model-pair drops and intervals. The revised parent verifies all 36 results against the preserved original calculation. Its earlier acceptance path checked only the child process exit status and could pass without any bootstrap results. That defect concerned the assurance path; it was not evidence of an incorrect bootstrap calculation.

The original per-call prompt and scorer hashes have not been recovered. This correction does not establish their complete historical identity or prove when the conflicting label entered each call. No new model output was generated. The correction does not authenticate historical architecture attribution, deployment interpretation, interface restrictions or width analysis. The revision supplies a newly specified voting calculation, distinct from the unrecovered historical procedure.

## Pooled entropy AUC

The original pooled AUC of 0.909 does not reproduce for the stated first-substrate pool. The corrected value is 0.7377403521412167, approximately 0.738. It uses 419 correct and 106 misattributed stored entropies: 32,766 higher-error pairs among 44,414 comparisons, with no tied pairs. Pair counting and average ranks agree in `pooled_auc.py`. The historical cause of the discrepancy remains unverified. The pooled statistic combines within-model and between-model comparisons; it does not establish discrimination within every model. The chance-ranking baseline is 0.5.

## Interpretation and source corrections

WITHDRAWN: the claim that the tested results establish that no entropy threshold transfers between models or that other audit methods must fail. The checked results concern named in-sample operating points and a membership-only check whose misattribution limitation follows from the error definition. No closed model was tested.

WITHDRAWN: the mixture-of-experts explanation attached to the tested Qwen 27B build. The retained upstream configuration describes a dense model, while complete historical binary-to-upstream binding remains unverified. The observations do not identify an architectural cause.

The original [Nguyen et al. comparison](https://arxiv.org/html/2511.07694v1#S4) conflates different estimators. PRO selects whole generated responses by sequence probability. Its K indexes responses, whereas this study measures token alternatives within a numeric span. Both estimator and task differ, so the cited result is not a direct replication or contradiction. The [semantic-entropy reference](https://www.nature.com/articles/s41586-024-07421-0) should name Farquhar, Kossen, Kuhn and Gal; Kirchhof was incorrectly included.

## Explorer corrections

The explorer displays the water-table substrate, not the separate SEC compensation experiment. Its accuracy and AUC now follow the selected decoding regime. Accuracy includes every stored call in that regime; AUC compares its correct and misattributed calls. The displayed entropy values preserve the stored precision. Excluded abstentions and inventions are identified separately. The nominal false-alarm target can differ from the observed rate because of finite counts, ties and percentile convention. Historical assertions of inevitable failure or deployment suitability have been withdrawn from the public description.

## Remaining evidence limits

The original historical paper is retained in version 1.0 for citation and audit. Version 1.1 supplies the corrected whole manuscript with the limits below. Complete historical prompts, scorer identities and source windows have not been recovered; some original documentary and supplementary numerical claims remain unverified. A fixed-reference pass checks only the calculations enumerated in REPRODUCTION.md.


## Further paper and bundle corrections

The main experiment records name Ollama 0.32.0. The separate determinism file names Ollama 0.24.0. The revision no longer implies a single runtime for both. Repeated matching answers are not proof of bit-level replay of the whole pipeline.

The retained ladder supplies a previously omitted first-substrate Qwen 35B pin and 594 result records matching the original fields of the deposited rescored rows. Matching records do not authenticate when the local file or pin was created. The newly added sweep contains the responses needed for the explicit voting calculation. Its historical scorer labels are not certified.

WITHDRAWN: the original approximate voting percentages, whose aggregation and denominator have not been recovered. The replacement requires a numeric majority across three presentations and excludes missing-target controls from both denominators. For temperature zero, individual calls are correct in 217/270 and majorities in 83/90 groups. For vanilla decoding, the counts are 212/270 and 80/90. Each majority uses three calls, and related questions are not independent population observations.

The separator comparison now names the reconstructed exact two-sided McNemar test and Holm family. Six of nine unclustered tests meet p < 0.05; five remain after Holm correction. Only three of nine filing-clustered intervals exclude zero. The paper retains abstention and correctness counts without asserting an unverified significance test for abstentions or a causal tokenizer explanation.

WITHDRAWN as findings: historical model-pull quantities, the custom-tag observation, the four-temperature probability probe, historical closed-interface restrictions, and table-width bands and correlation. Their original substance remains labelled unverified in the paper. The original 17.4 GB and 30.0 GB build-size entries remain unverified; the revised empirical table instead reports the recorded quantisation. The original illustrative transfer of Gemma's wider-sample ratio to Qwen, approximately 1% rather than 0.2%, is withdrawn: one model and condition cannot estimate or bound another model's wider performance.

The original historical selection account, about 30 available text files reduced to 25 by gates, remains unverified as a sequence. Stored selected-set counts and wider condition-B rates remain checkable. Shared code does not prove identical historical selection across presentations. No measured cost comparison supports the original claim that task-level checking is more expensive than relying on a model card.

Seven incomplete eight-bit condition-A calls were already in the original deposit. The revision reports their presence and does not present them as a complete paired arm. Later local experimental rows are excluded.

The literature discussion distinguishes black-box lineage testing from complete run identity, limits provenance-set guarantees to their stated asymptotic formulation, and removes an unsupported common denominator for dataset-licence rates. The comma-formatting studies are described separately with their task and condition limits. No cited method was replicated.

The original blanket denial of redistribution permission is withdrawn. Gemma and Llama terms grant conditional rights; recording a digest and redistributing weights are different acts. This revision makes no general legal-compliance determination. The claim that no personal data was processed is also withdrawn because executive-compensation filings identify people.

The original claim that every historical paper assertion could be reproduced from the ten-file bundle is withdrawn. The revised release regenerates its empirical tables from retained outputs and documents the missing source windows and historical identities. It does not turn missing records into new evidence.

VERIFICATION: source-sign evidence is identified in SOURCES.md. REPRODUCTION.md enumerates the arithmetic checks. Supplemental records support only the newly specified calculations and recorded fields; historical authenticity and causal explanations remain bounded as stated.

The guarantee concerns stored-output calculations and the documented source exception, not complete historical replay or source truth for every row. REPRODUCTION.md lists the retained datasets and additional checks. Unverified historical claims are labelled and excluded from retained findings.

## AI assistance, conflicts and limitations

The research design, method, sourcing decisions and analytical judgements are the author's. An Anthropic model assisted the original experiment, scripts and drafting. OpenAI GPT-6 assisted the source checks, calculations, code repairs and manuscript revision, so this text was artificially generated and was reviewed by the author before publication. The assisting models are not always neutral parties to the subject matter. Anthropic and OpenAI compete with providers discussed; OpenAI's closed-interface interests are relevant to the framing. Google Gemini supplied separate-model review of bounded corrections and has a direct Gemma interest in five corrected verdicts. No closed model was tested. Author research and publication decisions remain separate from model advice.

Guarantee: every retained measured result is traced to the primary record named in the Verification note. paper_tables.py regenerates the paper's six empirical tables from the supplied datasets. Modelled or estimated inputs are identified as such. A reader can check this without trusting either party.

What the author cannot guarantee: a language model's output can be wrong in ways that survive review. In prose the error is locally plausible and consistent in tone with what surrounds it; in code it simply runs, and a wrong constant or a mis-set filter still returns a clean number. Several methods have been deployed to mitigate this, including explicit instructions, internal red-teaming and cross-lab blindspot checks, but the author does not claim the review is exhaustive. Corrections are logged against the DOI when surfaced.

No warranty is offered beyond the terms of the CC BY 4.0 licence. Independent analysis and open-science documentation only.

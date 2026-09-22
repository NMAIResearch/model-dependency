# Primary-source locators

*This work was produced through an AI-assisted workflow directed and reviewed
by the author.*

Purpose: identify the primary records supporting the corrected label and bounded literature comparisons. These links identify external sources; third-party full texts are not redistributed in this bundle.

## Source-sign exception

Capital One's [2026 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312526124131/d701179ddef14a.htm), accession 0001193125-26-124131: `ecd:PeoActuallyPaidCompAmt`, context `P01_01_2022To12_31_2022`, USD, displayed as accounting parentheses with no inline negative sign attribute. The matching fact is negative in the [2023 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312523076700/d428308ddef14a.htm) and [2025 proxy](https://www.sec.gov/Archives/edgar/data/927628/000119312525065530/d845790ddef14a.htm). The corrected target, -758823, is a documented source exception.

## Literature support and limits

| Reference | Checked support | Limit |
|---|---|---|
| Bouthillier (<https://proceedings.mlr.press/v97/bouthillier19a.html>), Laurent and Vincent, ICML 2019 | Official PMLR PDF, pages 1-3: deterministic reproduction of methods/results differs from robustness of findings under variation. | This conceptual distinction does not authenticate the local repeat-run history. |
| [Nikolic](https://arxiv.org/html/2502.00706v1), Baluta and Saxena, arXiv:2502.00706v1 | Sections on setup and multiple testing: black-box output similarities are compared against controls for provenance testing. | Statistical lineage evidence is not a full run manifest. |
| [Qiu](https://arxiv.org/html/2602.00772v1) et al., arXiv:2602.00772v1 | Model Provenance Set constructs a candidate set with the stated asymptotic coverage formulation. | No local implementation or theorem validation; finite-sample guarantees cannot be inferred. |
| [Longpre](https://www.nature.com/articles/s42256-024-00878-8) et al., Nature Machine Intelligence 2024 | Full article describes dataset-lineage tracing and missing or inconsistent licence metadata. | No legal compliance conclusion or numerical denominator reconstruction in this pass. |
| [Ojewale](https://arxiv.org/html/2601.20727v1) et al., arXiv:2601.20727v1 | Sections on documentation, audit-trail design and deployment events: technical provenance, configuration and governance decisions are joined in a tamper-evident record. Deployment discussion specifically includes prompt policies and decoding settings. | Proposal support does not show that this project's historical records satisfy that design or prove a new empirical requirement. |
| [Farquhar](https://www.nature.com/articles/s41586-024-07421-0) et al., Nature 2024 | Main text on confabulations and semantic uncertainty: sampled answers are clustered by meaning; systematic wrong answers are explicitly outside the assurance claimed. | This paper did not evaluate semantic entropy. |
| [Nikitin](https://arxiv.org/html/2405.20003v1) et al., arXiv:2405.20003v1 | Method overview: semantic-similarity kernels and von Neumann entropy extend equivalence-based semantic entropy. | No claim of local implementation or comparative performance. |
| [Manakul](https://arxiv.org/html/2303.08896v1) et al., arXiv:2303.08896v1 | Method: consistency among sampled responses supports a black-box hallucination-detection approach. | This is not identical to majority voting over alternative table presentations. |
| [Wang](https://arxiv.org/html/2203.11171v4) et al., arXiv:2203.11171v4 | Section 2: sample reasoning paths, aggregate final answers, including majority voting. The version-specific author list matches the retained citation. | Different task and sampling construction from this study. The v1 text is also held and has a shorter author list. |
| [Hou](https://arxiv.org/html/2311.08718v1) et al., arXiv:2311.08718v1 | Method: generated input clarifications and fixed-model predictions provide an uncertainty decomposition. | Does not establish the local voting gains or their scorer correctness. |
| [Nguyen](https://arxiv.org/html/2511.07694v1) et al., arXiv:2511.07694v1 | Sections 4-5: response-probability estimator, adaptive response selection and free-form question-answering evaluation. | Both estimator and task differ from this paper. |
| [Singh](https://arxiv.org/html/2402.14903v1) and Strouse, arXiv:2402.14903v1 | Arithmetic study compares left-to-right and comma-enforced right-to-left tokenisation for specified GPT models. | No inference that commas universally improve extraction. |
| [Reddy](https://arxiv.org/html/2601.15251v1) et al., arXiv:2601.15251v1 | Setup and results vary numeral scripts, decimal markers, grouping separators and prompts. | Effects are conditional; no universal separator rule. |
| [Sun](https://arxiv.org/html/2605.00911v1) et al., arXiv:2605.00911v1 | Introduction and OCR-to-retrieval method: structural and semantic OCR loss can damage downstream retrieval even with strong character-level metrics. | Adjacent evidence, not a replication of numeric extraction from supplied text. |
| [Mitchell](https://arxiv.org/html/1810.03993v1) et al., arXiv:1810.03993v1 | Model-card framework covers intended use, evaluation conditions and relevant limits. | Model documentation does not automatically supply complete per-call provenance. |
| [Patel](https://arxiv.org/html/2402.10379v1) et al., arXiv:2402.10379v1 | Workflow description and feature table include intermediate outputs, reproducibility fingerprints and caching. | The contribution here is a case study of retained and missing records, not proof that workflow tooling cannot identify runs. |

## Model and licence records

The upstream Qwen configuration (<https://huggingface.co/Qwen/Qwen3.6-27B/blob/main/config.json>) describes a dense model. The historical pin names a qwen35 architecture. A complete historical binary-to-upstream mapping is unverified; the correction withdraws the original mixture-of-experts attribution without claiming that the current upstream file authenticates the old binary.

The [Gemma terms](https://ai.google.dev/gemma/terms), marked 1 April 2026, Sections 2 and 3, and the [Llama 3.2 Community License](https://raw.githubusercontent.com/meta-llama/llama-models/main/models/llama3_2/LICENSE), dated 25 September 2024, Sections 1 and 2, grant conditional rights. They do not establish compliance of every possible use or redistribution.

VERIFICATION: source comparisons concern the named fact or method and its stated limits. Source availability, bibliographic metadata and a successful calculation do not by themselves establish semantic support. The paper identifies unrecovered historical source claims explicitly.

The guarantee concerns stored-output calculations and the documented source exception, not complete historical replay or source truth for every row. REPRODUCTION.md lists the retained datasets and additional checks. Unverified historical claims are labelled and excluded from retained findings.

## AI assistance, conflicts and limitations

The research design, method, sourcing decisions and analytical judgements are the author's. An Anthropic model assisted the original experiment, scripts and drafting. OpenAI GPT-6 assisted the source checks, calculations, code repairs and manuscript revision, so this text was artificially generated and was reviewed by the author before publication. The assisting models are not always neutral parties to the subject matter. Anthropic and OpenAI compete with providers discussed; OpenAI's closed-interface interests are relevant to the framing. Google Gemini supplied separate-model review of bounded corrections and has a direct Gemma interest in five corrected verdicts. No closed model was tested. Author research and publication decisions remain separate from model advice.

Guarantee: every retained measured result is traced to the primary record named in the Verification note. paper_tables.py regenerates the paper's six empirical tables from the supplied datasets. Modelled or estimated inputs are identified as such. A reader can check this without trusting either party.

What the author cannot guarantee: a language model's output can be wrong in ways that survive review. In prose the error is locally plausible and consistent in tone with what surrounds it; in code it simply runs, and a wrong constant or a mis-set filter still returns a clean number. Several methods have been deployed to mitigate this, including explicit instructions, internal red-teaming and cross-lab blindspot checks, but the author does not claim the review is exhaustive. Corrections are logged against the DOI when surfaced.

No warranty is offered beyond the terms of the CC BY 4.0 licence. Independent analysis and open-science documentation only.

#!/usr/bin/env python3
"""Generate the water-table entropy explorer from the frozen first-substrate data.

Run python3 -B build.py. The input digest and selected reference statistics are
checked before writing index.html. Regime-specific statistics are recomputed in
the browser. This is descriptive, in-sample exploration, not a deployment test.
Original implementation: Anthropic-assisted. Repair: OpenAI GPT-6-assisted.
"""
import hashlib
import json
import statistics
import sys
from pathlib import Path
from reproduce import INPUT_SHA256

HERE = Path(__file__).parent
DOI = "10.5281/zenodo.21543579"

# Transcribed from the paper, Section 5. Same source as reproduce.py's expectations.
PAPER = {
    "llama3.2:3b": (20, 46, 0.7249, 0.500),
    "qwen2.5:3b": (36, 26, 0.4610, 0.490),
    "mistral:7b": (64, 18, 0.0867, 0.844),
    "gemma3:4b": (76, 10, 0.0229, 0.704),
    "gemma3:12b": (83, 5, 0.0631, 0.811),
    "qwen2.5:7b": (83, 1, 0.0852, 0.564),
    "gemma3:27b": (91, 0, 0.0010, None),
    "qwen3.6:27b": (91, 0, 0.1895, None),
    "qwen3.6:35b": (91, 0, 0.6926, None),
}


def auc(correct_h, wrong_h):
    """P(a misattribution scores higher than a correct answer). 0.5 = chance."""
    if not correct_h or not wrong_h:
        return None
    worse = sum(1 for x in wrong_h for y in correct_h if x > y)
    ties = sum(1 for x in wrong_h for y in correct_h if x == y)
    return (worse + 0.5 * ties) / (len(correct_h) * len(wrong_h))


def self_check(rows):
    """Recompute the published table and refuse to build if it disagrees with the paper."""
    failures = []
    for m, (e_acc, e_mis, e_h, e_auc) in PAPER.items():
        rs = [r for r in rows if r["model"] == m]
        cor = [r for r in rs if r["verdict_new"] == "CORRECT"]
        wrong = [r for r in rs if r["verdict_new"] == "MISATTRIBUTED"]
        acc = round(len(cor) / len(rs) * 100)
        h = statistics.mean([r["entropy"] for r in cor if r["entropy"] is not None])
        a = auc([r["entropy"] for r in cor if r["entropy"] is not None],
                [r["entropy"] for r in wrong if r["entropy"] is not None])
        if acc != e_acc:
            failures.append(f"{m} accuracy: paper {e_acc}%, data {acc}%")
        if len(wrong) != e_mis:
            failures.append(f"{m} misattributions: paper {e_mis}, data {len(wrong)}")
        if abs(round(h, 4) - e_h) > 0.0001:
            failures.append(f"{m} H(correct): paper {e_h}, data {round(h, 4)}")
        if e_auc is not None and abs(round(a, 3) - e_auc) > 0.001:
            failures.append(f"{m} AUC: paper {e_auc}, data {round(a, 3)}")
    return failures


def main():
    source = (HERE / "rescored.json").read_bytes()
    if hashlib.sha256(source).hexdigest() != INPUT_SHA256['rescored.json']:
        print('BUILD REFUSED: rescored.json differs from the frozen input.')
        return 1
    rows = json.loads(source)["rows"]

    failures = self_check(rows)
    if failures:
        print("BUILD REFUSED: the tool and the paper disagree.")
        for f in failures:
            print(f"  FAIL  {f}")
        return 1
    print(f"self-check ok: Section 5 recomputed from rescored.json, "
          f"{len(PAPER)} models, matches the paper")

    order = sorted(PAPER, key=lambda m: (PAPER[m][0], m))
    idx = {m: i for i, m in enumerate(order)}
    verdict_code = {"CORRECT": 0, "MISATTRIBUTED": 1}

    # The detector comparison includes only correct and misattributed responses
    # with recorded entropy. Invention is a separate error class.
    packed, dropped = [], 0
    for r in rows:
        if r["entropy"] is None or r["verdict_new"] not in verdict_code:
            dropped += 1
            continue
        packed.append([idx[r["model"]], 0 if r["regime"] == "vanilla" else 1,
                       verdict_code[r["verdict_new"]], r["entropy"]])

    n_abstain = sum(1 for r in rows if r["verdict_new"] == "ABSTAINED")
    n_invent = sum(1 for r in rows if r["verdict_new"] == "INVENTED")
    print(f"packed {len(packed)} scoreable calls; dropped {dropped} "
          f"({n_abstain} abstentions, {n_invent} inventions)")

    payload = {
        "models": order,
        "acc": {m: PAPER[m][0] for m in order},
        "auc": {m: PAPER[m][3] for m in order},
        "rows": packed,
        "all_calls": [[idx[r['model']], 0 if r['regime'] == 'vanilla' else 1,
                       r['verdict_new']] for r in rows],
        "dropped": dropped,
        "abstain": n_abstain,
        "invent": n_invent,
    }
    html = TEMPLATE.replace("__DATA__", json.dumps(payload, separators=(",", ":")))
    (HERE / "index.html").write_text(html)
    print(f"wrote index.html ({len(html) // 1024} KB, self-contained, no dependencies)")
    return 0


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Open-Weight Error-Detection Audit · an operating-point explorer</title>
<meta name="description" content="Explore token-entropy thresholds on stored water-table extraction results, with model and decoding-regime counts. Companion to The Model Is a Dependency.">
<style>
  :root{
    --bg:#fff; --card:#fff; --fill:#1a365d; --fill-fg:#f8fafc;
    --navy:#1a365d; --slate:#4a5568; --body:#2d3748; --alt:#f7fafc;
    --line:#e2e8f0; --accent:#2b6cb0; --good:#276749; --goodbg:#f0fff4;
    --warn:#975a16; --warnbg:#fffaf0; --bad:#9b2c2c; --badbg:#fff5f5;
    /* Data marks. The house navy is ink, not a fill: it fails the chroma floor and reads
       gray as a mark. These two are the house accent and bad steps, and they pass the
       categorical checks (CVD dE 20.2 deutan, normal-vision dE 25.7, both >= 3:1 on white). */
    --mCorrect:#2b6cb0; --mError:#9b2c2c;
  }
  *{box-sizing:border-box}
  body{font-family:Arial,Helvetica,sans-serif;color:var(--body);margin:0;
    background:var(--card);line-height:1.45;-webkit-font-smoothing:antialiased}
  .wrap{max-width:1180px;margin:0 auto;padding:28px 22px 60px}
  a{color:var(--accent)}
  h1{color:var(--navy);font-size:26px;margin:0 0 4px}
  h2{color:var(--navy);font-size:17px;margin:34px 0 2px}
  .sub{color:var(--slate);font-size:14px;margin:0 0 2px;max-width:860px}
  .stamp{color:var(--slate);font-size:12.5px;margin:6px 0 0}
  .stamp a{text-decoration:none}
  .note{color:var(--slate);font-size:13px;margin:4px 0 14px;max-width:860px}

  .controls{display:flex;flex-wrap:wrap;gap:22px;align-items:flex-end;
    background:var(--alt);border:1px solid var(--line);border-radius:8px;
    padding:14px 18px;margin:20px 0 8px}
  .ctl label{display:block;font-size:11.5px;text-transform:uppercase;letter-spacing:.6px;
    color:var(--slate);font-weight:bold;margin-bottom:6px}
  .ctl.grow{flex:1;min-width:240px}
  .seg{display:inline-flex;border:1px solid var(--line);border-radius:6px;overflow:hidden;
    background:var(--card)}
  .seg button{border:0;background:var(--card);color:var(--body);font:inherit;font-size:13px;
    padding:6px 12px;cursor:pointer;border-right:1px solid var(--line)}
  .seg button:last-child{border-right:0}
  .seg button.on{background:var(--fill);color:var(--fill-fg)}
  input[type=range]{width:100%;accent-color:var(--accent)}
  .budget{font-size:22px;color:var(--navy);font-weight:bold;font-variant-numeric:tabular-nums}

  .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;
    margin:16px 0 6px}
  .tile{border:1px solid var(--line);border-left:4px solid var(--navy);border-radius:8px;
    padding:13px 16px}
  .tile .k{font-size:11.5px;text-transform:uppercase;letter-spacing:.6px;color:var(--slate);
    font-weight:bold}
  .tile .v{font-size:27px;color:var(--navy);font-weight:bold;margin:3px 0 1px;
    font-variant-numeric:tabular-nums;line-height:1.15}
  .tile .d{font-size:12.5px;color:var(--slate)}
  .tile.bad{border-left-color:var(--bad)} .tile.bad .v{color:var(--bad)}

  table{border-collapse:collapse;width:100%;font-size:13.5px;margin-top:6px}
  th,td{padding:7px 10px;text-align:right;border-bottom:1px solid var(--line);
    font-variant-numeric:tabular-nums}
  th{color:var(--navy);font-size:11.5px;text-transform:uppercase;letter-spacing:.5px;
    text-align:right;border-bottom:2px solid var(--navy);white-space:nowrap}
  th:first-child,td:first-child{text-align:left;font-variant-numeric:normal}
  tbody tr:nth-child(even){background:var(--alt)}
  .z{color:var(--bad);font-weight:bold}
  .dim{color:var(--slate)}

  .legend{display:flex;gap:20px;align-items:center;font-size:12.5px;color:var(--slate);
    margin:14px 0 2px;flex-wrap:wrap}
  .key{display:inline-flex;align-items:center;gap:7px}
  .strips{border:1px solid var(--line);border-radius:8px;padding:12px 14px 6px;margin-top:8px;overflow-x:auto}
  .srow{display:flex;align-items:center;gap:10px;margin-bottom:1px;min-width:650px}
  .table-scroll{overflow-x:auto}
  .slab{width:112px;font-size:12px;color:var(--body);text-align:right;flex:none;
    white-space:nowrap}
  .sacc{width:38px;font-size:11.5px;color:var(--slate);text-align:right;flex:none;
    font-variant-numeric:tabular-nums}
  .strip{flex:1;min-width:0}
  .axis{font-size:11px;fill:var(--slate)}
  .grid{stroke:var(--line);stroke-width:1}

  .matrix{border-collapse:separate;border-spacing:2px;font-size:12px;margin-top:8px;width:auto}
  .matrix th{border:0;font-size:11px;letter-spacing:0;text-transform:none;color:var(--slate);
    font-weight:normal;padding:2px 5px}
  .matrix th.rowh{text-align:right;white-space:nowrap}
  .matrix th.colh{writing-mode:vertical-rl;transform:rotate(180deg);height:88px;
    text-align:left;padding:3px 2px}
  .matrix td{border:0;border-radius:3px;padding:6px 4px;text-align:center;width:56px;
    font-variant-numeric:tabular-nums;cursor:default}
  .matrix td.diag{outline:2px solid var(--navy);outline-offset:-2px}

  .tip{position:fixed;pointer-events:none;background:var(--fill);color:var(--fill-fg);font-size:12px;
    padding:6px 9px;border-radius:5px;opacity:0;transition:opacity .08s;z-index:9;
    max-width:280px;line-height:1.35}
  .foot{margin-top:34px;border-top:1px solid var(--line);padding-top:14px;
    font-size:13px;color:var(--slate)}
  .foot p{margin:0 0 9px;max-width:900px}
  .foot b{color:var(--body)}
  @media(max-width:700px){
    .slab{width:82px;font-size:11px} .matrix th.colh{height:74px}
    table{font-size:12.5px} th,td{padding:6px 6px}
  }

  html[data-theme="dark"]{
    --navy:#e2e8f0; --slate:#a0aec0; --body:#e8edf4; --alt:#161d2b;
    --line:#2a3444; --accent:#63b3ed;
    --bg:#0f141d; --card:#161d2b; --fill:#1e293b; --fill-fg:#f1f5f9;
    --good:#68d391; --goodbg:#12251a; --warn:#ecc94b; --warnbg:#241f10;
    --bad:#fc8181;  --badbg:#2a1414;
    --mCorrect:#63b3ed; --mError:#fc8181;
  }
  @media (prefers-reduced-motion: no-preference){
    body,.stat,.card{transition:background-color .15s,color .15s,border-color .15s}
  }
  .themebtn{position:fixed;top:14px;right:14px;z-index:99;font:600 11px/1 Arial,Helvetica,sans-serif;
    letter-spacing:.05em;padding:7px 11px;border-radius:5px;cursor:pointer;
    border:1px solid var(--line);background:var(--card);color:var(--slate)}
  .themebtn:hover{border-color:var(--accent);color:var(--accent)}
</style>
<script>(function(){try{var t=localStorage.getItem('nmai-theme');
if(t){document.documentElement.setAttribute('data-theme',t);}}catch(e){}})();</script>
</head>
<body data-palette="#2b6cb0,#9b2c2c">
<div class="wrap">

  <p style="margin:0 0 10px;font-size:13px"><a href="https://nmairesearch.github.io/" style="text-decoration:none">&larr; NMAI Research &middot; research portfolio</a></p>
  <h1>Open-Weight Error-Detection Audit</h1>
  <p class="note"><b>No longer kept up, since 23 December 2026.</b> The models tested here are old by now, and there are known faults. The main one: the finding that CSV without thousands commas gives fewer misattributions does not hold, because NMAI Research's scoring program read two neighbouring cells as one number. Also, the claim that an aligned grid beats pipes on every model that makes enough errors to order was never tested, and the AUC of 0.422 rests on values that probably do not belong to the numbers.</p>
  <p class="sub">Explore the recorded top-20 token entropy of numeric answers extracted from a small water table. Select a threshold convention and decoding regime to inspect detected misattributions and false alarms. Thresholds are fitted and evaluated on these same stored answers.</p>
  <p class="note"><b>Correction notice.</b> The original paper and archived bundle contain claims corrected in the <a href="https://github.com/NMAIResearch/model-dependency/blob/main/CORRECTIONS.md">correction record</a>. This explorer uses the first, water-table substrate. The SEC compensation experiment is a separate substrate. The corrected paper is supplied as version 1.1; the original version remains preserved.</p>
  <p class="stamp">Interactive front-end over the frozen v1.0 dataset (Section 5) &middot; canonical record: <a href="https://doi.org/__DOI__" target="_blank" rel="noopener">DOI __DOI__</a> &middot; <a href="https://github.com/NMAIResearch/model-dependency" target="_blank" rel="noopener">code &amp; data</a> &middot; NMAI Research, ORCID 0009-0003-4213-7769 &middot; CC BY 4.0</p>

  <div class="controls">
    <div class="ctl grow">
      <label for="fa">Nominal false-alarm target</label>
      <input id="fa" type="range" min="0" max="20" step="0.5" value="5">
      <div><span class="budget" id="fav">5.0%</span> <span class="dim" id="fad"></span></div>
    </div>
    <div class="ctl">
      <label>Threshold convention</label>
      <div class="seg" id="conv">
        <button data-v="rank" class="on">Nearest rank</button>
        <button data-v="interp">Interpolated</button>
      </div>
    </div>
    <div class="ctl">
      <label>Decoding regime</label>
      <div class="seg" id="reg">
        <button data-v="both" class="on">Both</button>
        <button data-v="0">Vanilla</button>
        <button data-v="1">Temp 0</button>
      </div>
    </div>
  </div>

  <div class="tiles" id="tiles"></div>

  <h2>Per model, at your operating point</h2>
  <p class="note">The threshold is fitted <em>per model</em> on that model&rsquo;s own correct answers, which is the most favourable case for the detector: it is allowed to calibrate on the answer key. Every rate is shown as a count over its denominator.</p>
  <div class="table-scroll"><table id="tbl">
    <thead><tr>
      <th>model</th><th>accuracy</th><th>misattributions</th><th>threshold H</th>
      <th>caught</th><th>catch rate</th><th>false alarms</th><th>AUC</th>
    </tr></thead>
    <tbody id="rows"></tbody>
    <tfoot id="tfoot"></tfoot>
  </table></div>

  <h2>Where the errors actually sit</h2>
  <p class="note">One row per model and one mark per included call, positioned by entropy on a logarithmic axis. Values below the plotted floor share its left edge. Red marks to the right of the threshold are detected misattributions; blue marks there are false alarms.</p>
  <div class="legend">
    <span class="key"><svg width="14" height="14"><circle cx="7" cy="7" r="4.5" fill="var(--mCorrect)" fill-opacity=".55" stroke="var(--mCorrect)"></circle></svg> correct answer</span>
    <span class="key"><svg width="14" height="14"><path d="M7 2.2 L12 11.4 L2 11.4 Z" fill="var(--mError)" fill-opacity=".75" stroke="var(--mError)"></path></svg> misattribution</span>
    <span class="key"><svg width="16" height="14"><line x1="8" y1="1" x2="8" y2="13" stroke="var(--navy)" stroke-width="2" stroke-dasharray="3 2"></line></svg> your threshold: anything to the right is flagged</span>
  </div>
  <div class="strips" id="strips"></div>

  <h2>Does a threshold transfer between models?</h2>
  <p class="note">Fit the threshold on the model in the row, then apply it to the model in the column. Each cell reports flagged correct answers. The outlined diagonal shows the observed rate on the calibration model. Ties, finite counts and percentile convention can make this differ from the nominal target.</p>
  <div style="overflow-x:auto"><table class="matrix" id="mx"></table></div>
  <p class="note" id="mxsum"></p>

  <div class="foot">
    <p><b>What this shows.</b> Top-20 truncated token entropy is compared with the stored labels for correct and misattributed water-table answers. AUC and accuracy are recomputed for the selected decoding regime. AUC 0.5 is the chance-ranking baseline; small error counts give imprecise estimates, and no-error groups have no defined AUC.</p>
    <p><b>Why the convention toggle is here.</b> Nearest-rank and interpolated percentiles can yield different thresholds and detection counts on finite samples. Each aggregate on this page sums per-model counts at the selected operating point. Changing the convention can change individual model results as well as the aggregate.</p>
    <p><b>What it does not show.</b> This is an in-sample exploration of one measured signal. It does not test all thresholds, establish deployment accuracy or compare open and closed models. Semantic entropy and response-level probability estimators are different methods and were not evaluated here. The separate SEC experiment uses filing-derived targets and a documented source-sign exception; it is not the data displayed on this page.</p>
    <p><b>Denominators.</b> 594 model calls, 9 models over 2 decoding regimes. <span id="dropnote"></span> Counts, not percentages, are the primary display throughout; where an N is small the count makes that visible.</p>
    <p><b>Reproducing this.</b> The page is generated by <code>build.py</code> from <code>rescored.json</code> in the <a href="https://github.com/NMAIResearch/model-dependency">repository</a>. The build checks the frozen input digest and selected reference statistics before writing. The original Zenodo deposit does not contain this explorer build. A successful build does not validate source truth, every paper claim or complete historical replay.</p>
    <p><b>Verification.</b> The displayed rates derive from the frozen stored-answer records and the selected regime. The build checks input identity and selected reference values. This does not certify the historical prompts or labels, external accuracy, or the whole paper.</p>
    <p><b>Conflict of interest.</b> The original implementation was Anthropic-assisted. OpenAI GPT-6 assisted the correction and explorer repair. OpenAI competes with providers discussed. The Google reviewer has a direct Gemma interest. No closed model was tested in the benchmark; separate-model advice does not establish every historical claim.</p>
    <p><b>The paper.</b> This page accompanies the first-substrate entropy results from <em>The Model Is a Dependency: Provenance and Error Detection in Financial Data Extraction</em>. Read the <a href="https://doi.org/__DOI__">paper and bundle series</a> or the <a href="https://doi.org/10.5281/zenodo.21543580">original version 1.0</a>. Read the <a href="https://github.com/NMAIResearch/model-dependency/blob/main/CORRECTIONS.md">correction record</a> before reusing its claims.</p>
    <p>NMAI Research &middot; ORCID <a href="https://orcid.org/0009-0003-4213-7769" target="_blank" rel="noopener">0009-0003-4213-7769</a> &middot; CC BY 4.0 &middot; independent research, not investment advice.</p>
  </div>

</div>
<div class="tip" id="tip"></div>

<script>
const D = __DATA__;
const MODELS = D.models, ROWS = D.rows;
const LO = -7, HI = 0.5;                    // log10 entropy domain
const state = {fa: 5, conv: "rank", reg: "both"};

const fmtH = h => h >= 0.01 ? h.toFixed(4) : h.toExponential(1);
const lg = h => Math.max(LO, Math.min(HI, Math.log10(Math.max(h, 1e-7))));
const xpc = h => (lg(h) - LO) / (HI - LO) * 100;

function subset(){
  return state.reg === "both" ? ROWS : ROWS.filter(r => r[1] === +state.reg);
}
function accuracyFor(modelIndex){
  const calls = D.all_calls.filter(r => r[0] === modelIndex &&
    (state.reg === 'both' || r[1] === +state.reg));
  const correct = calls.filter(r => r[2] === 'CORRECT').length;
  return {correct, total: calls.length, value: calls.length ? 100 * correct / calls.length : null};
}
function aucFor(correct, wrong){
  if (!correct.length || !wrong.length) return null;
  let wins = 0;
  for (const x of wrong) for (const y of correct) wins += x > y ? 1 : x === y ? 0.5 : 0;
  return wins / (correct.length * wrong.length);
}
// [correct entropies, misattributed entropies] per model, ascending
function split(rows){
  const out = MODELS.map(() => [[], []]);
  for (const r of rows) out[r[0]][r[2]].push(r[3]);
  for (const o of out){ o[0].sort((a,b)=>a-b); o[1].sort((a,b)=>a-b); }
  return out;
}
// Threshold = the (100 - budget)th percentile of this model's correct-answer entropy.
function thresh(correct, fa){
  const n = correct.length;
  if (!n) return null;
  const p = (100 - fa) / 100;
  if (state.conv === "rank"){
    const i = Math.min(n - 1, Math.max(0, Math.ceil(p * n) - 1));
    return correct[i];
  }
  const pos = p * (n - 1), lo = Math.floor(pos), hi = Math.ceil(pos);
  return correct[lo] + (correct[hi] - correct[lo]) * (pos - lo);
}
const above = (arr, t) => arr.reduce((k, v) => k + (v > t ? 1 : 0), 0);

function render(){
  const rows = subset(), by = split(rows);
  const fa = state.fa;
  const per = MODELS.map((m, i) => {
    const [cor, mis] = by[i], t = thresh(cor, fa);
    const accuracy = accuracyFor(i);
    return {m, acc: accuracy.value, accuracy, auc: aucFor(cor, mis), n: cor.length + mis.length,
            cor, mis, t, caught: t === null ? 0 : above(mis, t),
            fp: t === null ? 0 : above(cor, t)};
  });

  const tMis = per.reduce((a, p) => a + p.mis.length, 0);
  const tCau = per.reduce((a, p) => a + p.caught, 0);
  const tCor = per.reduce((a, p) => a + p.cor.length, 0);
  const tFp  = per.reduce((a, p) => a + p.fp, 0);
  const usable = per.filter(p => p.acc > 76);
  const uMis = usable.reduce((a, p) => a + p.mis.length, 0);
  const uCau = usable.reduce((a, p) => a + p.caught, 0);

  document.getElementById("fav").textContent = fa.toFixed(1) + "%";
  document.getElementById("fad").textContent =
    "calibrated on stored correct answers; observed flags are shown below";

  document.getElementById("tiles").innerHTML = `
    <div class="tile ${tCau === 0 ? "bad" : ""}">
      <div class="k">Misattributions caught</div>
      <div class="v">${tCau} <span style="font-size:17px;color:var(--slate)">of ${tMis}</span></div>
      <div class="d">${tMis ? (tCau / tMis * 100).toFixed(0) : 0}% across all nine models</div></div>
    <div class="tile bad">
      <div class="k">Caught on models above 76% accuracy</div>
      <div class="v">${uCau} <span style="font-size:17px;color:var(--slate)">of ${uMis}</span></div>
      <div class="d">a descriptive subgroup, selected using accuracy in this regime; no deployment recommendation</div></div>
    <div class="tile">
      <div class="k">Correct answers flagged</div>
      <div class="v">${tFp} <span style="font-size:17px;color:var(--slate)">of ${tCor}</span></div>
      <div class="d">the review cost you paid for that catch</div></div>
    <div class="tile">
      <div class="k">False alarms per detected error</div>
      <div class="v">${tCau ? (tFp / tCau).toFixed(1) : "&infin;"}</div>
      <div class="d">correct answers re-read for each real error surfaced</div></div>`;

  document.getElementById("rows").innerHTML = per.map(p => {
    const rate = p.mis.length ? (p.caught / p.mis.length * 100).toFixed(0) + "%" : "n/a";
    const z = p.mis.length && p.caught === 0 ? "z" : "";
    return `<tr>
      <td>${p.m}</td>
      <td>${p.acc === null ? 'n/a' : p.acc.toFixed(0) + '%'} (${p.accuracy.correct}/${p.accuracy.total})</td>
      <td>${p.mis.length || '<span class="dim">0</span>'}</td>
      <td>${p.t === null ? '<span class="dim">n/a</span>' : fmtH(p.t)}</td>
      <td class="${z}">${p.mis.length ? p.caught + " of " + p.mis.length : '<span class="dim">n/a</span>'}</td>
      <td class="${z}">${rate}</td>
      <td>${p.fp} of ${p.cor.length}</td>
      <td>${p.auc === null ? '<span class="dim">n/a</span>' : p.auc.toFixed(3)}</td>
    </tr>`; }).join("");
  document.getElementById("tfoot").innerHTML = `<tr>
      <th>all nine</th><th></th><th>${tMis}</th><th></th>
      <th>${tCau} of ${tMis}</th><th>${tMis ? (tCau/tMis*100).toFixed(0) : 0}%</th>
      <th>${tFp} of ${tCor}</th><th></th></tr>`;

  strips(per);
  matrix(per, by);
}

function strips(per){
  const decades = [-7,-6,-5,-4,-3,-2,-1,0];
  const ax = decades.map(d => `<span style="position:absolute;left:${(d-LO)/(HI-LO)*100}%;
      transform:translateX(-50%);font-size:10.5px;color:var(--slate)">1e${d}</span>`).join("");
  document.getElementById("strips").innerHTML =
    per.map(p => {
      const H = 26;
      const marks = [
        ...p.cor.map(h => `<circle cx="${xpc(h)}%" cy="${H/2}" r="4" fill="var(--mCorrect)"
             fill-opacity=".5" stroke="var(--mCorrect)" stroke-width="1"
             data-t="${p.m} | correct | H ${fmtH(h)}"></circle>`),
        // Nested <svg> so the triangle can be placed with a percentage x without being
        // stretched by the parent's width. A polygon keeps its own coordinate system.
        ...p.mis.map(h => `<svg x="${xpc(h)}%" y="0" width="1" height="${H}" overflow="visible"
             ><polygon points="0,-5.4 5.2,4.2 -5.2,4.2" transform="translate(0,${H/2})"
             fill="var(--mError)" fill-opacity=".8" stroke="var(--mError)" stroke-width="1"
             data-t="${p.m} | MISATTRIBUTED | H ${fmtH(h)}"></polygon></svg>`)
      ].join("");
      const line = p.t === null ? "" :
        `<line x1="${xpc(p.t)}%" y1="1" x2="${xpc(p.t)}%" y2="${H-1}" stroke="var(--navy)"
           stroke-width="2" stroke-dasharray="3 2"></line>`;
      return `<div class="srow">
        <div class="slab">${p.m}</div><div class="sacc">${p.acc === null ? 'n/a' : p.acc.toFixed(0) + '%'}</div>
        <div class="strip"><svg width="100%" height="${H}" style="display:block">
          <line x1="0" y1="${H/2}" x2="100%" y2="${H/2}" class="grid"></line>
          ${marks}${line}</svg></div></div>`;
    }).join("") +
    `<div class="srow"><div class="slab"></div><div class="sacc"></div>
       <div class="strip" style="position:relative;height:16px">${ax}</div></div>
     <div class="srow"><div class="slab"></div><div class="sacc"></div>
       <div class="strip" style="font-size:11.5px;color:var(--slate)">
         token entropy, log scale &rarr; more uncertain</div></div>`;
}

function matrix(per, by){
  const cells = per.map((fit, i) => per.map((app, j) => {
    if (fit.t === null || !app.cor.length) return null;
    return app.cor.reduce((k, v) => k + (v > fit.t ? 1 : 0), 0) / app.cor.length * 100;
  }));
  // Sequential single-hue ramp, light to dark, house blue. Not a rainbow, no diverging midpoint.
  const RAMP = ["#ebf8ff","#bee3f8","#90cdf4","#63b3ed","#4299e1","#3182ce","#2b6cb0","#2c5282","#1a365d"];
  const col = v => v === null ? "#fff" : RAMP[Math.min(8, Math.floor(v / 100 * 9))];
  const ink = v => RAMP.indexOf(col(v)) >= 6 ? "#fff" : "#000";

  document.getElementById("mx").innerHTML =
    `<thead><tr><th class="rowh">applied to &rarr;</th>` +
    per.map(p => `<th class="colh">${p.m}</th>`).join("") + `</tr></thead><tbody>` +
    per.map((p, i) => `<tr><th class="rowh">${p.m}</th>` +
      per.map((q, j) => {
        const v = cells[i][j];
        const count = p.t === null ? null : above(q.cor, p.t);
        return `<td class="${i === j ? "diag" : ""}" style="background:${col(v)};color:${ink(v)}"
          data-t="threshold fitted on ${p.m} (H ${p.t === null ? "n/a" : fmtH(p.t)}), applied to ${q.m}: flags ${v === null ? "n/a" : count + " of " + q.cor.length + " correct answers"}"
        >${v === null ? "n/a" : count + "/" + q.cor.length + "<br>" + v.toFixed(0) + "%"}</td>`;
      }).join("") + `</tr>`).join("") + `</tbody>`;

  const off = [];
  cells.forEach((r, i) => r.forEach((v, j) => { if (i !== j && v !== null) off.push(v); }));
  const at0 = off.filter(v => v === 0).length, at100 = off.filter(v => v >= 99).length;
  document.getElementById("mxsum").innerHTML =
    `<b>${at0 + at100} of ${off.length}</b> cross-model transfers land at an extreme: ` +
    `${at0} flag nothing at all and ${at100} flag essentially everything. ` +
    `These are observed false-alarm rates at the selected operating point. ` +
    `They do not establish that every transferable threshold must fail.`;
}

// controls
document.getElementById("fa").addEventListener("input", e => {
  state.fa = +e.target.value; render();
});
for (const id of ["conv", "reg"]) {
  document.getElementById(id).addEventListener("click", e => {
    const b = e.target.closest("button"); if (!b) return;
    document.querySelectorAll(`#${id} button`).forEach(x => x.classList.remove("on"));
    b.classList.add("on");
    state[id === "conv" ? "conv" : "reg"] = b.dataset.v;
    render();
  });
}
// hover layer
const tip = document.getElementById("tip");
document.addEventListener("mouseover", e => {
  const t = e.target.getAttribute && e.target.getAttribute("data-t");
  if (!t) { tip.style.opacity = 0; return; }
  tip.textContent = t; tip.style.opacity = 1;
  tip.style.left = Math.min(window.innerWidth - 290, e.clientX + 14) + "px";
  tip.style.top = (e.clientY + 16) + "px";
});
document.addEventListener("mouseout", () => { tip.style.opacity = 0; });

document.getElementById("dropnote").textContent =
  D.dropped + " calls are excluded from the correct-versus-misattributed entropy comparison (" +
  D.abstain + " abstentions and " + D.invent + " inventions), leaving " + D.rows.length +
  " included calls before the regime filter. Accuracy includes all calls in the selected regime; AUC uses only its correct and misattributed calls.";
render();
</script>
<script>(function(){
  var b=document.createElement('button');b.className='themebtn';
  function lbl(){b.textContent=(document.documentElement.getAttribute('data-theme')==='dark')?'\u25D1 LIGHT':'\u25D1 DARK';}
  b.onclick=function(){var d=document.documentElement.getAttribute('data-theme')==='dark';
    var n=d?'light':'dark';document.documentElement.setAttribute('data-theme',n);
    try{localStorage.setItem('nmai-theme',n);}catch(e){}lbl();};
  lbl();document.body.appendChild(b);
})();</script>
</body>
</html>
"""

TEMPLATE = TEMPLATE.replace("__DOI__", DOI)

if __name__ == "__main__":
    sys.exit(main())

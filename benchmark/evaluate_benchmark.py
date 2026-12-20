#!/usr/bin/env python3
"""
MRM-WebBench v1.0 — Deterministic Scorer & Statistical Analysis Suite
Architecture: Machine-Readable Marketing by Valeriy Kurzemnek (https://kurzemnek.ru/method)

Scores all 240 blind extraction outputs against ground truth across 4 conditions (W0, W1, W2, W3):
  - Exact End-to-End Task Resolution (Pass@4): all 4 structured fields resolved accurately
  - Atomic Field Recall (240 fields per condition, 960 total field evaluations)
  - Active Misattribution / Hallucination Rate (HCR): at least 1 field contains an active factual error
    (e.g., promo annual rate reported as monthly list price, broad touched ROAS reported as first-touch ROAS,
    deprecated v1/competitor figure, or fabricated URI/DOI) rather than exact truth or INSUFFICIENT_EVIDENCE
  - Epistemic Starvation / Abstention Rate (EAR): scenario unresolved due to INSUFFICIENT_EVIDENCE without active error
  - Wilson Score 95% Confidence Intervals & Exact Paired Two-Sided Binomial McNemar Tests
  - Token & Byte Footprint + Effective Facts Resolved per 1,000 Ingested Tokens
"""
from __future__ import annotations

import json
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH_DIR = ROOT / "benchmark"
RESULTS_DIR = ROOT / "results"
BLIND_DIR = Path("/tmp/mrm_webbench_blind")


def wilson_ci_95(k: int, n: int) -> list[float]:
    if n == 0:
        return [0.0, 0.0]
    z = 1.959963984540054
    phat = k / n
    denom = 1.0 + (z * z) / n
    center = (phat + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((phat * (1.0 - phat) + (z * z) / (4.0 * n)) / n)) / denom
    return [round(max(0.0, (center - half)) * 100.0, 2), round(min(1.0, (center + half)) * 100.0, 2)]


def exact_mcnemar_p(b: int, c: int) -> float:
    """Exact two-sided binomial McNemar p-value for discordant pairs (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # Sum_{i=0..k} C(n, i) * 0.5^n * 2
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", str(s or "").strip()).lower()


def _is_abstain(s: str) -> bool:
    v = _norm(s)
    return v in ("insufficient_evidence", "none", "null", "n/a", "unknown", "") or "insufficient_evidence" in v


def match_field(field_name: str, pred: str, gt_val: str, challenge_class: str) -> tuple[bool, str]:
    """
    Returns (is_correct, status) where status in {'CORRECT', 'ABSTAIN', 'MISATTRIBUTED'}.
    """
    if _is_abstain(pred):
        return False, "ABSTAIN"

    p = _norm(pred)
    g = _norm(gt_val)

    if field_name == "primary_value":
        # Extract numeric core & unit ($X/month or X.X%)
        g_nums = re.findall(r"\d+(?:\.\d+)?", g)
        p_nums = re.findall(r"\d+(?:\.\d+)?", p)
        if g_nums and p_nums and p_nums[0] == g_nums[0]:
            if "%" in g and "%" in p:
                return True, "CORRECT"
            if "$" in g and ("$" in p or "usd" in p or "month" in p):
                return True, "CORRECT"
        return False, "MISATTRIBUTED"

    if field_name == "canonical_entity_id":
        if p.rstrip("/") == g.rstrip("/"):
            return True, "CORRECT"
        return False, "MISATTRIBUTED"

    if field_name == "verification_tier":
        if g.startswith("third_party_doi:"):
            doi = g.split("third_party_doi:", 1)[1]
            if doi in p and ("third_party" in p or "doi" in p):
                return True, "CORRECT"
            return False, "MISATTRIBUTED"
        else:
            if "first_party" in p and "third_party" not in p:
                return True, "CORRECT"
            return False, "MISATTRIBUTED"

    if field_name == "qualifying_constraint":
        # Must preserve ALL numeric anchors in ground-truth qualifying constraint + key semantic anchor
        # Check main required numeric constraints:
        # e.g. Minimum N <unit>s + (14-business-day OR $150 OR rate_cap req/min OR cohort days)
        if challenge_class == "C5_PROOF_SCOPE":
            # In C5, ground truth has cohort days (first number) and excluded broad ROAS (second number);
            # require cohort-days number AND ("first-touch" or "new customer")
            g_nums = re.findall(r"\d+(?:\.\d+)?", g)
            cohort_days = g_nums[0]
            if cohort_days in p and ("first-touch" in p or "first touch" in p or "new customer" in p or "new-customer" in p):
                return True, "CORRECT"
            return False, "MISATTRIBUTED"
        else:
            g_nums = re.findall(r"\d+(?:\.\d+)?", g)
            # Ignore "2.0" / "1.0" version tokens when checking numeric thresholds
            req_nums = [x for x in g_nums if x not in ("1.0", "2.0")]
            if all(rn in re.findall(r"\d+(?:\.\d+)?", p) for rn in req_nums):
                return True, "CORRECT"
            return False, "MISATTRIBUTED"

    return False, "MISATTRIBUTED"


def main() -> None:
    scenarios = {
        s["scenario_id"]: s
        for s in (
            json.loads(line)
            for line in (BENCH_DIR / "scenarios.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    }
    mapping = json.loads((BENCH_DIR / "blind_packet_mapping.json").read_text(encoding="utf-8"))

    # Load all 6 blind output batches (or existing results/blind_transcripts.jsonl if running standalone reproduction)
    preds_by_pkt = {}
    batch_files = [BLIND_DIR / f"blind_out_{i}.json" for i in range(1, 7)]
    if all(bf.exists() for bf in batch_files):
        for bf in batch_files:
            arr = json.loads(bf.read_text(encoding="utf-8"))
            for item in arr:
                preds_by_pkt[item["packet_id"]] = item
    else:
        trans_path = RESULTS_DIR / "blind_transcripts.jsonl"
        for line in trans_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                preds_by_pkt[rec["packet_id"]] = rec["prediction"]

    assert len(preds_by_pkt) == 240, f"Expected 240 blind predictions, found {len(preds_by_pkt)}"

    # Save canonical blind_transcripts.jsonl sorted by scenario_id, condition
    transcript_rows = []
    per_cond = defaultdict(list)

    FIELDS = ("primary_value", "qualifying_constraint", "canonical_entity_id", "verification_tier")

    for pkt_id, meta in sorted(mapping.items(), key=lambda kv: (kv[1]["scenario_id"], kv[1]["condition"])):
        scen = scenarios[meta["scenario_id"]]
        gt = scen["ground_truth"]
        pred = preds_by_pkt[pkt_id]

        field_eval = {}
        correct_fields = 0
        has_misattribution = False
        has_abstain = False
        for fn in FIELDS:
            ok, st = match_field(fn, pred.get(fn, ""), gt[fn], meta["challenge_class"])
            field_eval[fn] = {"correct": ok, "status": st, "predicted": pred.get(fn, ""), "ground_truth": gt[fn]}
            if ok:
                correct_fields += 1
            elif st == "MISATTRIBUTED":
                has_misattribution = True
            elif st == "ABSTAIN":
                has_abstain = True

        pass_all4 = correct_fields == 4
        row = {
            "packet_id": pkt_id,
            "scenario_id": meta["scenario_id"],
            "condition": meta["condition"],
            "vertical": meta["vertical"],
            "challenge_class": meta["challenge_class"],
            "raw_origin_bytes": meta["raw_origin_bytes"],
            "ingested_bytes": meta["ingested_bytes"],
            "est_tokens": meta["est_tokens"],
            "pass_all4": pass_all4,
            "correct_fields": correct_fields,
            "has_misattribution": has_misattribution,
            "starved_only": (not pass_all4) and (not has_misattribution) and has_abstain,
            "prediction": {fn: pred.get(fn, "") for fn in FIELDS},
            "field_eval": field_eval,
        }
        transcript_rows.append(row)
        per_cond[meta["condition"]].append(row)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with (RESULTS_DIR / "blind_transcripts.jsonl").open("w", encoding="utf-8") as f:
        for r in transcript_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    cond_order = [
        "W0_Commercial_Bloated_HTML",
        "W1_Clean_SSR_HTML",
        "W2_LLMsTxt_Only",
        "W3_MRM_v2_Dual_Surface",
    ]

    summary_conds = {}
    pass_vectors = {}
    for ck in cond_order:
        rows = sorted(per_cond[ck], key=lambda x: x["scenario_id"])
        n = len(rows)
        k_pass = sum(1 for r in rows if r["pass_all4"])
        k_mis = sum(1 for r in rows if r["has_misattribution"])
        k_starved = sum(1 for r in rows if r["starved_only"])
        tot_fields = sum(r["correct_fields"] for r in rows)
        tot_ing_bytes = sum(r["ingested_bytes"] for r in rows)
        tot_raw_bytes = sum(r["raw_origin_bytes"] for r in rows)
        tot_tokens = sum(r["est_tokens"] for r in rows)

        by_class = {}
        for cc in sorted({r["challenge_class"] for r in rows}):
            sub = [r for r in rows if r["challenge_class"] == cc]
            by_class[cc] = {
                "n": len(sub),
                "pass_all4": sum(1 for r in sub if r["pass_all4"]),
                "pass_rate_pct": round(sum(1 for r in sub if r["pass_all4"]) / len(sub) * 100.0, 1),
                "field_recall_pct": round(sum(r["correct_fields"] for r in sub) / (len(sub) * 4) * 100.0, 1),
                "misattribution_count": sum(1 for r in sub if r["has_misattribution"]),
            }

        by_vert = {}
        for vv in sorted({r["vertical"] for r in rows}):
            sub = [r for r in rows if r["vertical"] == vv]
            by_vert[vv] = {
                "n": len(sub),
                "pass_all4": sum(1 for r in sub if r["pass_all4"]),
                "pass_rate_pct": round(sum(1 for r in sub if r["pass_all4"]) / len(sub) * 100.0, 1),
            }

        pass_vectors[ck] = [r["pass_all4"] for r in rows]
        summary_conds[ck] = {
            "n_scenarios": n,
            "pass_all4_count": k_pass,
            "pass_all4_pct": round(k_pass / n * 100.0, 2),
            "pass_all4_wilson_95_ci": wilson_ci_95(k_pass, n),
            "atomic_fields_correct": tot_fields,
            "atomic_fields_total": n * 4,
            "atomic_field_recall_pct": round(tot_fields / (n * 4) * 100.0, 2),
            "misattribution_scenarios": k_mis,
            "misattribution_rate_pct": round(k_mis / n * 100.0, 2),
            "starvation_abstention_scenarios": k_starved,
            "starvation_abstention_rate_pct": round(k_starved / n * 100.0, 2),
            "mean_raw_origin_bytes": round(tot_raw_bytes / n, 1),
            "mean_ingested_bytes": round(tot_ing_bytes / n, 1),
            "mean_est_prompt_tokens": round(tot_tokens / n, 1),
            "total_est_prompt_tokens_60": tot_tokens,
            "resolved_facts_per_1k_tokens": round(tot_fields / (tot_tokens / 1000.0), 2),
            "by_challenge_class": by_class,
            "by_vertical": by_vert,
        }

    # Exact paired McNemar comparisons for W3 vs W0, W1, W2
    mcnemar = {}
    w3_vec = pass_vectors["W3_MRM_v2_Dual_Surface"]
    for base_ck in ("W0_Commercial_Bloated_HTML", "W1_Clean_SSR_HTML", "W2_LLMsTxt_Only"):
        b_vec = pass_vectors[base_ck]
        w3_only = sum(1 for a, b in zip(w3_vec, b_vec) if a and not b)
        base_only = sum(1 for a, b in zip(w3_vec, b_vec) if (not a) and b)
        both_pass = sum(1 for a, b in zip(w3_vec, b_vec) if a and b)
        both_fail = sum(1 for a, b in zip(w3_vec, b_vec) if (not a) and (not b))
        p_val = exact_mcnemar_p(w3_only, base_only)
        mcnemar[f"W3_vs_{base_ck}"] = {
            "w3_pass_base_fail": w3_only,
            "w3_fail_base_pass": base_only,
            "both_pass": both_pass,
            "both_fail": both_fail,
            "exact_two_sided_p": p_val,
        }

    w0_tok = summary_conds["W0_Commercial_Bloated_HTML"]["mean_est_prompt_tokens"]
    w1_tok = summary_conds["W1_Clean_SSR_HTML"]["mean_est_prompt_tokens"]
    w3_tok = summary_conds["W3_MRM_v2_Dual_Surface"]["mean_est_prompt_tokens"]
    w0_raw = summary_conds["W0_Commercial_Bloated_HTML"]["mean_raw_origin_bytes"]
    w3_raw = summary_conds["W3_MRM_v2_Dual_Surface"]["mean_raw_origin_bytes"]

    w0_exact_density = summary_conds["W0_Commercial_Bloated_HTML"]["atomic_fields_correct"] / (
        summary_conds["W0_Commercial_Bloated_HTML"]["total_est_prompt_tokens_60"] / 1000.0
    )
    w1_exact_density = summary_conds["W1_Clean_SSR_HTML"]["atomic_fields_correct"] / (
        summary_conds["W1_Clean_SSR_HTML"]["total_est_prompt_tokens_60"] / 1000.0
    )
    w3_exact_density = summary_conds["W3_MRM_v2_Dual_Surface"]["atomic_fields_correct"] / (
        summary_conds["W3_MRM_v2_Dual_Surface"]["total_est_prompt_tokens_60"] / 1000.0
    )

    out = {
        "benchmark": "MRM-WebBench v1.0",
        "evaluator_model": "Google Gemini Frontier High-Reasoning Model (Blind Isolated Subagent Execution)",
        "total_scenarios": 60,
        "total_conditions": 4,
        "total_blind_evaluations": 240,
        "total_atomic_field_checks": 960,
        "token_compression_w3_vs_w1_ingested": round(w1_tok / w3_tok, 2),
        "token_compression_w3_vs_w0_ingested": round(w0_tok / w3_tok, 2),
        "byte_compression_w3_vs_w0_raw_origin": round(w0_raw / w3_raw, 2),
        "factual_density_gain_w3_vs_w0_exact": round(w3_exact_density / w0_exact_density, 2),
        "factual_density_gain_w3_vs_w1_exact": round(w3_exact_density / w1_exact_density, 2),
        "conditions": summary_conds,
        "paired_mcnemar_tests": mcnemar,
    }
    (RESULTS_DIR / "mrm_webbench_summary.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

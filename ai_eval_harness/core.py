from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ScoreResult:
    passed: bool
    score: float
    reason: str


def load_suite(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def run_suite(suite: dict[str, Any]) -> dict[str, Any]:
    case_results = []
    total_score = 0.0
    total_weight = 0.0
    passed_cases = 0
    for case in suite.get("cases", []):
        result = run_case(case)
        case_results.append(result)
        total_score += result["score"] * result["weight"]
        total_weight += result["weight"]
        passed_cases += int(result["passed"])
    score = total_score / total_weight if total_weight else 0.0
    return {
        "name": suite.get("name", "unnamed-suite"),
        "score": round(score, 4),
        "passed_cases": passed_cases,
        "total_cases": len(case_results),
        "passed": passed_cases == len(case_results) and len(case_results) > 0,
        "cases": case_results,
    }


def run_case(case: dict[str, Any]) -> dict[str, Any]:
    output = str(case.get("output", ""))
    scorer_results = []
    total_score = 0.0
    total_weight = 0.0
    for scorer in case.get("scorers", []):
        weight = float(scorer.get("weight", 1.0))
        scored = score_output(output, scorer)
        scorer_results.append(
            {
                "type": scorer.get("type"),
                "weight": weight,
                "passed": scored.passed,
                "score": scored.score,
                "reason": scored.reason,
            }
        )
        total_score += scored.score * weight
        total_weight += weight
    score = total_score / total_weight if total_weight else 0.0
    threshold = float(case.get("threshold", 1.0))
    return {
        "id": case.get("id", "unnamed-case"),
        "score": round(score, 4),
        "weight": total_weight,
        "threshold": threshold,
        "passed": score >= threshold,
        "scorers": scorer_results,
    }


def score_output(output: str, scorer: dict[str, Any]) -> ScoreResult:
    typ = scorer.get("type")
    value = scorer.get("value")
    if typ == "contains":
        ok = str(value).lower() in output.lower()
        return ScoreResult(ok, 1.0 if ok else 0.0, f"contains {value!r}")
    if typ == "not_contains":
        ok = str(value).lower() not in output.lower()
        return ScoreResult(ok, 1.0 if ok else 0.0, f"does not contain {value!r}")
    if typ == "exact":
        ok = output.strip() == str(value).strip()
        return ScoreResult(ok, 1.0 if ok else 0.0, f"exact match {value!r}")
    if typ == "regex":
        ok = re.search(str(value), output, flags=re.IGNORECASE | re.MULTILINE) is not None
        return ScoreResult(ok, 1.0 if ok else 0.0, f"regex {value!r}")
    if typ == "json_field_equals":
        field = scorer.get("field")
        try:
            data = json.loads(output)
        except json.JSONDecodeError:
            return ScoreResult(False, 0.0, "output is not valid JSON")
        got = data.get(field)
        ok = got == value
        return ScoreResult(ok, 1.0 if ok else 0.0, f"field {field!r} equals {value!r}")
    raise ValueError(f"unknown scorer type: {typ}")


def markdown_report(result: dict[str, Any]) -> str:
    lines = [
        f"# Eval Report: {result['name']}",
        "",
        f"Score: **{result['score']:.2%}**",
        f"Cases: **{result['passed_cases']} / {result['total_cases']} passed**",
        "",
        "| Case | Score | Status |",
        "| --- | ---: | --- |",
    ]
    for case in result["cases"]:
        status = "pass" if case["passed"] else "fail"
        lines.append(f"| `{case['id']}` | {case['score']:.2%} | {status} |")
    lines.append("")
    for case in result["cases"]:
        lines.append(f"## {case['id']}")
        for scorer in case["scorers"]:
            status = "pass" if scorer["passed"] else "fail"
            lines.append(f"- {status}: {scorer['reason']} (weight {scorer['weight']})")
        lines.append("")
    return "\n".join(lines)

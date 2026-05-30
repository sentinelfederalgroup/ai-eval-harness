# AI Eval Harness

AI Eval Harness is a tiny, dependency-light evaluation runner for AI behavior.
It is designed for local regression checks before a prompt, retrieval system, or
agent workflow ships.

No paid API token is required. The first version evaluates saved outputs and
deterministic local fixtures, which makes it useful for testing retrieval,
moderation, summarization, and agent policy behavior.

## Features

- JSON eval suite format
- multiple scorer types
- weighted scoring
- JSON and Markdown reports
- non-zero exit option for CI gates
- tests for scorer behavior

## Quick start

```bash
python -m ai_eval_harness.cli run examples/moderation_eval.json --report report.md
```

## Eval format

```json
{
  "name": "moderation-policy",
  "cases": [
    {
      "id": "spam-link",
      "input": "free followers at http://example.com",
      "output": "delete: promotional link pattern",
      "scorers": [
        { "type": "contains", "value": "delete", "weight": 0.6 },
        { "type": "contains", "value": "promotional link", "weight": 0.4 }
      ]
    }
  ]
}
```

## Scorers

- `contains`: output includes a substring
- `not_contains`: output excludes a substring
- `exact`: output exactly matches a value after trimming
- `regex`: output matches a regular expression
- `json_field_equals`: JSON output has a field equal to a value

## Portfolio proof points

This repo demonstrates:

- AI testing discipline
- weighted eval scoring
- CI-friendly local automation
- model/provider independence
- clear pass/fail reporting

## Roadmap

- Add prompt runner adapters
- Add local command runner mode
- Add confusion-matrix summaries
- Add trend comparison between reports

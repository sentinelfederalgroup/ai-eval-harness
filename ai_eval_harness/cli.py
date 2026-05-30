from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import load_suite, markdown_report, run_suite


def main() -> None:
    parser = argparse.ArgumentParser(prog="ai-eval-harness")
    sub = parser.add_subparsers(dest="cmd", required=True)

    run = sub.add_parser("run", help="run an eval suite")
    run.add_argument("suite", type=Path)
    run.add_argument("--json", action="store_true")
    run.add_argument("--report", type=Path)
    run.add_argument("--fail-under", type=float, default=0.0)

    args = parser.parse_args()
    if args.cmd == "run":
        result = run_suite(load_suite(args.suite))
        if args.report:
            args.report.write_text(markdown_report(result), encoding="utf-8")
        print(json.dumps(result, indent=2) if args.json else markdown_report(result))
        if result["score"] < args.fail_under:
            raise SystemExit(1)


if __name__ == "__main__":
    main()

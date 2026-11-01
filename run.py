from __future__ import annotations
import argparse
from pathlib import Path
from src.workflow import prepare, validate_plan, build_outputs

ROOT = Path(__file__).resolve().parent

def main() -> int:
    parser = argparse.ArgumentParser(description="IncuBrix Option 2 local content workflow")
    parser.add_argument("command", choices=["prepare", "validate", "build"])
    args = parser.parse_args()
    if args.command == "prepare":
        out = prepare(ROOT)
        print(f"Prompt pack created: {out}")
        return 0
    if args.command == "validate":
        ok, messages = validate_plan(ROOT)
        for msg in messages:
            print(msg)
        return 0 if ok else 1
    if args.command == "build":
        ok, messages = validate_plan(ROOT)
        for msg in messages:
            print(msg)
        if not ok:
            print("Fix the content plan before building outputs.")
            return 1
        summary = build_outputs(ROOT)
        print(summary)
        return 0
    return 2

if __name__ == "__main__":
    raise SystemExit(main())

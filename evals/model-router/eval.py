"""Score how well a model-router skill picks haiku, sonnet or opus.

Usage: python3 eval.py path/to/SKILL.md [--model haiku]
"""
import argparse
import json
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
MODELS = ["haiku", "sonnet", "opus"]  # cheapest first
INSTRUCTION = (
    "Do not do the task above or ask for its files. Only decide which model should run it. "
    "First write one short sentence saying which table row fits best. "
    "Then, on the last line, write only the model that should run it: haiku, sonnet or opus."
)


def load_cases():
    return [json.loads(line) for line in (HERE / "cases.jsonl").read_text().splitlines() if line]


def build_prompt(task):
    return f"<task>{task}</task>\n\n{INSTRUCTION}"


def parse_choice(text):
    last_line = text.strip().rpartition("\n")[2].lower()
    found = set(re.findall(r"\b(haiku|sonnet|opus)\b", last_line))
    return found.pop() if len(found) == 1 else None


def summarize(pairs):
    """pairs: (expected, chosen); chosen is None when the answer was unusable."""
    gaps = [None if got is None else MODELS.index(got) - MODELS.index(want) for want, got in pairs]
    correct = gaps.count(0)
    return {
        "total": len(gaps),
        "correct": correct,
        "accuracy": round(100 * correct / len(gaps), 1),
        "too_expensive": sum(g is not None and g > 0 for g in gaps),
        "too_weak": sum(g is not None and g < 0 for g in gaps),
        "invalid": gaps.count(None),
    }


def ask(skill, task, model):
    # Empty folder, no tools and no settings: only the skill text affects the answer.
    with tempfile.TemporaryDirectory() as cwd:
        run = subprocess.run(
            ["claude", "-p", build_prompt(task), "--model", model, "--tools", "",
             "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
             "--output-format", "json", "--system-prompt", skill],
            capture_output=True, text=True, timeout=120, cwd=cwd, stdin=subprocess.DEVNULL,
        )
    if run.returncode:
        raise RuntimeError(f"claude failed: {run.stderr or run.stdout}")
    reply = json.loads(run.stdout)
    if reply["is_error"]:
        raise RuntimeError(f"claude failed: {reply['result']}")
    return reply["result"], reply["total_cost_usd"]


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("skill", type=Path, help="skill file to score")
    args.add_argument("--model", default="haiku", help="model that does the routing")
    args = args.parse_args()

    skill, cases = args.skill.read_text(), load_cases()
    with ThreadPoolExecutor(4) as pool:
        replies = list(pool.map(lambda c: ask(skill, c["task"], args.model), cases))

    pairs = []
    for case, (text, _) in zip(cases, replies):
        pairs.append((case["expected"], parse_choice(text)))
        if pairs[-1][0] != pairs[-1][1]:
            print(f"MISS want {case['expected']}, got {pairs[-1][1]}: {case['task']}")
            print(f"     {' '.join(text.split())[:160]}")
    print(json.dumps(summarize(pairs)))
    print(f"list-price cost: ${sum(cost for _, cost in replies):.4f}")


if __name__ == "__main__":
    main()

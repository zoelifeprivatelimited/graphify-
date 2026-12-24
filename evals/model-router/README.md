# model-router eval

Scores how well the `model-router` skill picks Haiku, Sonnet or Opus.
30 tasks, 10 per model, graded by code. Follows the code-graded pattern in
Anthropic's `misc/building_evals` cookbook.

    python3 eval.py SKILL.md                  # score a skill file, with Haiku routing
    python3 eval.py SKILL.md --model sonnet   # let Sonnet do the routing
    python3 -m unittest                       # test the scorer (free, no model calls)

Needs a signed-in `claude` CLI. A Haiku run uses about $0.01 of usage at list price.

- The skill itself is private and is not in this repo. Pass the path to your own copy.
- `cases.jsonl` holds the tasks and expected answers. The answers were drafted by
  Claude from the skill's table: correct any you disagree with.
- `too_weak` is the costly kind of mistake (a hard task sent to a small model);
  `too_expensive` only wastes money.
- Scores move by a case or two between runs. Run it 3 times before trusting a change.

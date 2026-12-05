# AI Usage

## Tools used

- **Claude Code** (in the terminal) for writing and reviewing code, running
  tests and checking the program's output.
- **Claude chat** for planning and for explanations of concepts I didn't
  know yet.

## How I worked

Before writing any code, I set rules for Claude Code in a `CLAUDE.md` file:
standard library plus pytest only, describe the plan before writing code,
work in small steps (about 30 lines at a time), explain every line
afterwards, and never commit for me. I had it propose the file structure,
data format, function list and edge cases first, and approved the plan
before any code was written.

For `core.py` I alternated between two approaches:

1. **AI writes, I review.** Claude Code wrote the function, explained it
   line by line, and I read every line before accepting it.
2. **I write, AI reviews.** I wrote the function myself, then asked Claude
   to review it for bugs and style issues and to check it against the plan.

| Function | Written by | Reviewed by |
|---|---|---|
| `load_expenses` | Claude | me |
| `save_expenses` | me | Claude |
| `add_expense` | Claude | me |
| `filter_by_category` | me | Claude |
| `parse_month`, `filter_by_month` | Claude | me |
| `summarize` | me | Claude |
| `delete_expense` | Claude | me |
| `parse_date` | me | Claude |

Claude also wrote the 27 pytest tests, both parts of the command-line
interface (`cli.py` and `budget.py`), the GitHub Actions workflow, and
drafts of `README.md` and `AGENTS.md`, which I reviewed. I chose every
commit message and committed each change myself after reviewing it.

## Where AI helped

- **Edge cases I hadn't thought of.** When Claude wrote `load_expenses`, it
  pointed out two cases I hadn't considered: an empty file counts as
  invalid JSON, and a file with valid JSON that isn't a list would be
  returned as-is.
- **A real bug in my code.** In `save_expenses` I had typed `ident=2`
  instead of `indent=2`. Claude ran a save-then-load test, which crashed
  with a `TypeError`, and showed the one-word fix. It also pointed out
  missing blank lines and line breaks, and suggested
  `ensure_ascii=False` so non-English letters like `é` are saved as
  themselves instead of as escape codes like `é`.
- **Rejecting infinity.** After writing `add_expense`, Claude pointed out
  that `"inf"` was still accepted as an amount. I had it add a check, since
  no one can spend an infinite amount of money.
- **Explaining trade-offs.** When `parse_month` and `filter_by_month` were
  split, Claude explained that `filter_by_month` is only correct when the
  month has gone through `parse_month` first: `"2026-1"` would otherwise
  match October to December. A test now covers this.
- **Reviews of my own functions.** For `filter_by_category`, Claude found
  no bugs, only a missing line break, and pointed out that my function
  name differed from the plan, so I renamed it. For `summarize`, it pointed
  out that an empty list returns a grand total of `0` instead of `0.0`.
  This is harmless, but worth remembering when writing tests.
- **Checking its own work.** Claude ran each function with sample inputs,
  ran the program end to end on a copy of the code so my real data wasn't
  touched, and checked that the README examples matched the real output.

## Where AI was wrong or needed correcting

- **Changing the plan without being asked.** When I asked Claude to write
  `filter_by_month` with validation inside, it suggested dropping
  `parse_month` from the plan. I told it to follow the plan, and it split
  the code into a separate `parse_month`.
- **Missing the `TypeError` fix.** When reviewing `parse_date`, Claude noted
  that passing `None` would raise `TypeError` instead of `ValueError`, but
  called it harmless. When I asked for fixes, it reworded the error
  messages but did not add `TypeError` handling. I caught this by reading
  the diff: `parse_month` and `parse_date` still said `except ValueError:`.
  I then asked for `except (TypeError, ValueError):` explicitly.
- **Missing a check from its own plan.** The approved plan said infinite
  amounts should be rejected, but the first version of `add_expense`
  accepted them. Claude flagged this itself after testing.
- **A display bug in AI-written code.** While checking the README examples,
  Claude found that category names longer than 12 characters (like
  `entertainment`) break the column alignment in `list` and `summary`.
  The bug is in output code Claude wrote.

## What I'd do differently

- **Write tests earlier.** I wrote all of `core.py` before any tests.
  Writing tests alongside each function would have caught issues like the
  `indent` typo through pytest instead of a one-off check.
- **Be more precise in instructions.** The `TypeError` mix-up came from an
  instruction that could be read more than one way. Naming the exact
  change I want would have avoided it.
- **Review large pieces in smaller parts.** The test file (about 190 lines)
  was written in one go, against my own 30-line rule. Asking for it in
  smaller batches would have made it easier to review each test properly.

# Dry-run gate

This local tool issues no GitHub writes, runs no Actions jobs, and never executes proposed code. Run the script from a trusted checkout, with the **project repository as your working directory**. Never run the PR's copy of the checker. This prototype is not a GitHub required check or an auto-merger.

## Archive check

Fetch the base and candidate refs into the project repository. Freeze both full commit IDs. Supply active tasks from a coordinator-controlled JSON file, such as `{"https://github.com/example/lab/issues/1":{"active":true}}`.

```sh
python3 /trusted/research-handoff/scripts/dry_run_gate.py archive \
  --base "$BASE_SHA" --head "$HEAD_SHA" --base-ref origin/main \
  --tasks /trusted/active-tasks.json
```

The entire commit diff is checked. Only ordinary non-executable files may be added under a **new** `notes/<id>/` directory. Each note requires `NOTE.md` and a [claim manifest](../templates/claim.json). No contributor edits to checkpoints, scripts, workflows, existing notes, or receipts. The base must contain the expected commit and be an ancestor of the proposal; fetch and recheck before acting. This is not an atomic remote merge precondition.

- Exit **0**, `archive_candidate`: structural candidate. Still review relevance, presence of secrets or private data, and note content.
- Exit **2**, `hold`: missing note/manifest or no coordinator-confirmed active task.
- Exit **1**, `reject`: policy or input failure.

## Receipt check

Provide three **trusted coordinator exports**, not documents from a proposal:

- `--registry`: map claim ID to an object with `author`, `reviewer`, `verdict` (`pass` to reuse), `claim_sha256`, `inputs` (named full Git IDs or SHA-256 digests), `scope`, `method`, and `evidence`. Additional provenance such as model/version may be recorded.
- `--current-inputs`: map named inputs and `claim:<id>` to current digests. List every relevant dependency explicitly; this prototype does not walk a dependency graph.
- `--trusted-reviewers`: array of authenticated reviewer IDs maintained outside contributor control.

```sh
python3 /trusted/research-handoff/scripts/dry_run_gate.py receipts \
  --registry /trusted/receipts.json --current-inputs /trusted/current-inputs.json \
  --trusted-reviewers /trusted/reviewers.json
```

A passing receipt can be reused only within its recorded scope and only against unchanged pins. A changed pin stales the affected receipt for the current inputs, not the historical record. Self-reviews and unlisted identities are not trusted. This tool compares trusted records; it does **not** authenticate signers, validate scientific claims, promote checkpoints, or make automation safe without a real permission boundary.

## Tests

From the toolkit root:

```sh
python3 -m unittest discover -s tests -v
```

## Milestone admission

New proposals need the milestone object from the claim template. It records a checked finding, a route-retiring counterexample, or a validated instrument that unlocks a specific calculation. The named evidence must be a new artifact in that note directory; replay is declarative and is never executed by the gate. Missing declarations are held. The checker cannot infer novelty from prose.

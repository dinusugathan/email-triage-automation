# Email triage demo

Offline Python 3.10+ prototype. No dependencies, API keys or live client data. The 20 fictional `.eml` files include a repeated email, an unknown client, a suspicious instruction, conflicting request types and indirect language.

## Run

```sh
python triage.py
python evaluate.py
python -m unittest -v
```

`triage.py` reads the local sample folder, parses sender and plain-text body, maps the sender domain to a fictional company registry, applies request/urgency rules and exports `results.csv`. `evaluate.py` compares against `expected.csv` (intended labels) and prints field and row agreement. The extra decision/reason fields are triage hints only. No tickets are created, no email commands are executed and no data is sent externally.

Use a different folder with `python triage.py --input path/to/emails --output output.csv`.

## Evidence and limits

See [test results](test_results.txt), [extracted data](results.csv) and the [one-page failure note](failure_note.md). The 20 synthetic samples were authored alongside the rules, so this is a demonstration, not an independent production accuracy study. Six rows require review. A candidate is not authorization to create a ticket. Header identity, cross-run deduplication, HTML-only content, attachments and contextual language need further work.

## AI disclosure

ChatGPT generated this prototype, synthetic email fixtures, reference labels, tests and documentation and executed the checks in its Python environment. During execution, a reporting bug in `evaluate.py` (iterating dictionary keys rather than values) was identified and corrected. The applicant should independently review, run and understand the code before presenting it. No claim is made that the applicant authored or personally tested this version.

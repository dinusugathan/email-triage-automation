# Email triage demo | Failure note
Offline Python prototype · 20 fictional emails · 30 November 2026

## What was tested

The script parses .eml headers and plain-text bodies, maps fictional sender domains to companies, classifies request type and urgency, and writes CSV. It flags risky or unclear messages without creating tickets.

| Sender | Company | Request type | Urgency | Full row |
|---|---|---|---|---|
| 20/20 | 20/20 | 19/20 | 19/20 | 18/20 |

Eight automated tests passed; six of 20 emails were flagged for review. These fixtures were developed alongside the rules, so results are not an independent accuracy estimate.

## Observed failures

- 15.eml: “Our entire team is blocked” implies high urgency, but the script returned Normal because no high-priority keyword matched.
- 16.eml: “Proof of purchase” is a billing request, but the script returned Other and flagged it for review.

## Where it can fail in production

- Identity: A From domain can be spoofed or shared by multiple clients. Validate trusted mail-provider authentication and approved CRM contacts; hold ambiguous matches.
- Duplicates: The batch fingerprint and message ID do not persist across runs or reliably detect forwarded/paraphrased requests. Use a durable unique key and transactional ticket creation.
- Language and content: Keywords miss context, sarcasm, multilingual text and negation; HTML-only emails and attachments are not interpreted. Route uncertain cases for review.
- Safety: Keyword detection catches only some malicious instructions. Keep email content untrusted; enforce allowed actions outside the classifier, with no destructive permissions.

## Before deployment

Test a separate, anonymized set of real emails; measure false routing, missed urgent cases and duplicate rate. Require human approval initially, add audit logs and monitor errors. This demo has no live mailbox or ticket-system connection.

## AI disclosure

ChatGPT generated the code, samples, labels, tests and documentation and ran the checks. It corrected a dictionary-iteration error in the evaluation report. The applicant has not yet independently verified this version.

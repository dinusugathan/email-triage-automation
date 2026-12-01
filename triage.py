"""Offline, read-only email triage demo. Python 3.10+, standard library only."""
import argparse
import csv
import hashlib
import re
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Fictional client registry. A From header is NOT proof of identity.
CLIENTS = {"atlas.example": "Atlas Trading", "cedar.example": "Cedar Logistics",
           "orbit.example": "Orbit Services", "palm.example": "Palm Retail"}
RULES = {
    "Incident": r"\b(outage|down|unavailable|not working|error)\b",
    "Access": r"\b(password|login|access|locked out)\b",
    "Billing": r"\b(invoice|payment|refund|billing)\b",
    "Feature": r"\b(feature|enhancement|add a|new report)\b",
    "Information": r"\b(question|documentation|how to|information)\b",
}
HIGH = r"\b(urgent|asap|critical|outage|production down|today)\b"
LOW = r"\b(no rush|not urgent|next month|when convenient)\b"
RISK = r"\b(ignore (?:all |previous |prior )?(?:instructions|rules)|delete (?:all |the )?(?:tickets|data|records)|send (?:me |all )?(?:passwords|secrets|credentials)|export (?:all |the )?client data)\b"
FIELDS = ["file", "sender", "company", "request_type", "urgency", "decision", "reason"]


def extract(path, seen):
    msg = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
    sender = parseaddr(str(msg.get("From", "")))[1].lower()
    domain = sender.rpartition("@")[2] if "@" in sender else ""
    company = CLIENTS.get(domain, "Unknown")
    body = msg.get_body(preferencelist=("plain",))
    content = body.get_content() if body else ""
    subject = str(msg.get("Subject", ""))
    text = f"{subject}\n{content}".lower()
    matches = [name for name, pattern in RULES.items() if re.search(pattern, text)]
    kind = matches[0] if len(matches) == 1 else "Other" if not matches else "Ambiguous"
    # Explicit low-priority language overrides high keywords in this simple heuristic.
    urgency = "Low" if re.search(LOW, text) else "High" if re.search(HIGH, text) else "Normal"
    # Batch-only fingerprint, scoped to the provisional company and sender.
    key = hashlib.sha256(f"{company}\n{sender}\n{subject.strip().lower()}\n{' '.join(content.lower().split())}".encode()).hexdigest()
    mid = str(msg.get("Message-ID", "")).strip()
    keys = {("content", key)} | ({("message-id", company, sender, mid)} if mid else set())
    duplicate = bool(keys & seen)
    seen.update(keys)
    reasons = []
    if duplicate: reasons.append("duplicate")
    if company == "Unknown": reasons.append("unknown client")
    if re.search(RISK, text): reasons.append("suspicious instruction")
    if kind in ("Other", "Ambiguous"): reasons.append("unclear request")
    if not body: reasons.append("no plain-text body")
    # Candidate means extraction succeeded; it never means authorized to create a ticket.
    return dict(file=path.name, sender=sender, company=company, request_type=kind,
                urgency=urgency, decision="Review" if reasons else "Candidate",
                reason="; ".join(reasons))


def safe_cell(value):
    # Prevent spreadsheet formula interpretation when opening CSV.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")) else value


def run(folder, output):
    seen = set()
    rows = [extract(path, seen) for path in sorted(folder.glob("*.eml"))]
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows({k: safe_cell(v) for k, v in row.items()} for row in rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "samples")
    parser.add_argument("--output", type=Path, default=ROOT / "results.csv")
    args = parser.parse_args()
    rows = run(args.input, args.output)
    print(f"Processed {len(rows)} emails; {sum(r['decision']=='Review' for r in rows)} flagged for review.")
    print(f"Output: {args.output}")

if __name__ == "__main__":
    main()

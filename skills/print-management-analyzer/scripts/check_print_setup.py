"""Reads an export of F&O Print management setup (CSV) and prints, as plain
text: the rows it found, the resolution path for one scenario if you give
one, and flags for common setup problems.

It only reads the file. It never connects to F&O.

    python3 check_print_setup.py export.csv
    python3 check_print_setup.py export.csv --company USMF \
        --document "Customer invoice" --account US-001

Optional: --transaction <document number> for a transaction-level scenario.

Expected columns (see references/export-format.md):
Environment, Company, Module, DocumentType, Level, Account, OriginalOrCopy,
ReportFormat, Destination, Copies, FooterText, Stop, ConditionOrder,
ConditionSummary. EmailTo and Description are optional.

The flags are hints for the person or assistant reading the output. Each one
still has to be checked in the Print management setup page.

Needs only Python 3.9 or later, no extra packages.
"""

import argparse
import csv
import re
import sys
from collections import defaultdict

REQUIRED_COLUMNS = [
    "Environment", "Company", "Module", "DocumentType", "Level", "Account",
    "OriginalOrCopy", "ReportFormat", "Destination", "Copies", "FooterText",
    "Stop", "ConditionOrder", "ConditionSummary",
]
OPTIONAL_COLUMNS = ["EmailTo", "Description"]
PRODUCTION_NAMES = {"PROD", "PRODUCTION", "PRD", "LIVE"}
OUTBOUND_DESTINATIONS = {"EMAIL", "E-MAIL", "PRINTER"}
CATCH_ALL = {"all", "*", "any", "true", "(all)", "all records"}
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})")
VALUE_FIELDS = ["ReportFormat", "Destination", "Copies", "FooterText", "Stop"]


def mask(text):
    """Hides the local part of every email address: ***@contoso.com."""
    return EMAIL.sub(lambda m: "***@" + m.group(1), text or "")


def is_yes(value):
    return (value or "").strip().lower() in {"yes", "y", "true", "1"}


def is_production(environment):
    return environment.strip().upper() in PRODUCTION_NAMES


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        rows = [{k: (v or "").strip() for k, v in row.items() if k} for row in reader]
    return columns, rows


def record_key(row):
    """Rows that describe the same record at the same level."""
    return (row["Company"], row["Module"], row["DocumentType"], row["Level"],
            row["Account"], row["OriginalOrCopy"])


def describe(row):
    if is_yes(row["Stop"]):
        return "Stop (no output)"
    parts = [
        f"format {row['ReportFormat'] or '(blank)'}",
        f"destination {row['Destination'] or '(blank)'}",
        f"copies {row['Copies'] or '(blank)'}",
        f"footer {row['FooterText']!r}" if row["FooterText"] else "no footer",
    ]
    if row.get("EmailTo"):
        parts.append(f"email to {mask(row['EmailTo'])}")
    return ", ".join(parts)


def split_record(rows):
    """Returns (default row or None, conditional rows in evaluation order)."""
    default = [r for r in rows if not r["ConditionOrder"]]
    conditions = sorted(
        (r for r in rows if r["ConditionOrder"]),
        key=lambda r: (float(r["ConditionOrder"]) if re.fullmatch(r"\d+(\.\d+)?", r["ConditionOrder"]) else 1e9),
    )
    return (default[0] if default else None), conditions


def group_records(rows):
    records = defaultdict(list)
    for row in rows:
        records[record_key(row)].append(row)
    return records


def unreachable(conditions):
    """Conditions that can never be used because an earlier one always wins."""
    found = []
    for j, later in enumerate(conditions):
        later_text = later["ConditionSummary"].strip().lower()
        for earlier in conditions[:j]:
            earlier_text = earlier["ConditionSummary"].strip().lower()
            if (earlier_text in CATCH_ALL or later_text == earlier_text
                    or later_text.startswith(earlier_text + " and ")):
                found.append((later, earlier))
                break
    return found


def flags_for(env_rows):
    flags = []
    records = group_records(env_rows)
    environment = env_rows[0]["Environment"]

    # Module-level default for each record, used to spot account overrides.
    module_default = {}
    for key, rows in records.items():
        if key[3].lower() == "module":
            default, _ = split_record(rows)
            if default:
                module_default[(key[0], key[1], key[2], key[5])] = default

    for key, rows in sorted(records.items()):
        company, module, document, level, account, name = key
        where = f"{company} / {document} / {level}{' ' + account if account else ''} / {name}"
        default, conditions = split_record(rows)

        if level.lower() in {"account", "transaction"}:
            parent = module_default.get((company, module, document, name))
            if default and parent:
                changed = [f for f in VALUE_FIELDS if default[f] != parent[f]]
                if changed:
                    detail = "; ".join(f"{f}: module {parent[f] or '(blank)'} -> here {default[f] or '(blank)'}" for f in changed)
                    flags.append(("ACCOUNT-OVERRIDE", where, f"replaces the module setting ({detail})"))
            elif rows:
                flags.append(("ACCOUNT-OVERRIDE", where, "record exists at this level, so it replaces the module record for this account"))
            if default and not is_yes(default["Stop"]) and (not default["ReportFormat"] or not default["Destination"]):
                flags.append(("BLANK-OVERRIDE", where, "override with blank format or destination still replaces the module record"))

        for row in rows:
            if is_yes(row["Stop"]):
                flags.append(("STOP-SET", where, "Stop is Yes: this record produces no output"))

        if conditions and default is None:
            flags.append(("MISSING-DEFAULT", where,
                          "conditional settings but no default row in the export; can't tell what happens when no condition matches"))

        for later, earlier in unreachable(conditions):
            flags.append(("UNREACHABLE-CONDITION", where,
                          f"condition {later['ConditionOrder']} ({later['ConditionSummary']}) can never be used: "
                          f"condition {earlier['ConditionOrder']} ({earlier['ConditionSummary']}) is tried first and already matches every document that this one would match"))

        if not is_production(environment):
            for row in rows:
                if not is_yes(row["Stop"]) and row["Destination"].upper() in OUTBOUND_DESTINATIONS:
                    flags.append(("NONPROD-OUTBOUND", where,
                                  f"{row['Destination']} in a non-production environment ({environment or 'environment not stated'}) could reach real customers or vendors"))

    # Copy with a different format than the original, per module and per account scope.
    scopes = defaultdict(dict)
    for key, rows in records.items():
        company, module, document, level, account, name = key
        default, _ = split_record(rows)
        if default:
            scopes[(company, module, document, level.lower(), account)][name] = default
    for (company, module, document, level, account), recs in sorted(scopes.items()):
        if level == "module":
            effective = dict(recs)
        else:
            effective = dict(scopes.get((company, module, document, "module", ""), {}))
            effective.update(recs)
        original = next((r for n, r in effective.items() if n.lower().startswith("original")), None)
        if not original or is_yes(original["Stop"]):
            continue
        for name, copy in effective.items():
            if name.lower().startswith("copy") and not is_yes(copy["Stop"]) and copy["ReportFormat"] != original["ReportFormat"]:
                where = f"{company} / {document} / {level}{' ' + account if account else ''}"
                flags.append(("COPY-FORMAT-DIFFERS", where,
                              f"original uses {original['ReportFormat'] or '(blank)'}, {name} uses {copy['ReportFormat'] or '(blank)'}"))

    # Same document, different module-level original format across legal entities.
    by_document = defaultdict(dict)
    for (company, module, document, name), row in module_default.items():
        if name.lower().startswith("original"):
            by_document[(module, document)][company] = row["ReportFormat"]
    for (module, document), formats in sorted(by_document.items()):
        if len(set(formats.values())) > 1:
            detail = ", ".join(f"{c}: {f or '(blank)'}" for c, f in sorted(formats.items()))
            flags.append(("FORMAT-DIFFERS-ACROSS-COMPANIES", f"{module} / {document}", detail))

    return flags


def resolve(env_rows, company, document, account, transaction):
    records = group_records(env_rows)
    names = sorted({k[5] for k in records if k[0] == company and k[2] == document},
                   key=lambda n: (not n.lower().startswith("original"), n))
    lines = [f"Scenario: {document} in {company}"
             + (f" for account {account}" if account else "")
             + (f", transaction {transaction}" if transaction else "")]
    if not names:
        lines.append("  No rows for this company and document in the export.")
        return lines
    levels = []
    if transaction:
        levels.append(("Transaction", transaction))
    if account:
        levels.append(("Account", account))
    levels.append(("Module", ""))
    for name in names:
        lines.append(f"  {name}:")
        chosen = None
        for level, acct in levels:
            rows = [r for k, rs in records.items() for r in rs
                    if k[0] == company and k[2] == document and k[3].lower() == level.lower()
                    and k[4] == acct and k[5] == name]
            label = f"{level}{' ' + acct if acct else ''}"
            if not rows:
                lines.append(f"    {label}: no row in the export, look one level up")
                continue
            chosen = (label, rows)
            lines.append(f"    {label}: row found, this level wins")
            break
        if not chosen:
            lines.append("    No level has this record: not in the export")
            continue
        label, rows = chosen
        default, conditions = split_record(rows)
        for row in conditions:
            lines.append(f"      condition {row['ConditionOrder']} ({row['ConditionSummary']}): {describe(row)}")
        if conditions:
            lines.append("      Conditions are tried in this order, the first match is used. Which one matches depends on the document's data.")
        if default:
            lines.append(f"      default: {describe(default)}")
        else:
            lines.append("      default: not in the export")
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--company")
    parser.add_argument("--document")
    parser.add_argument("--account", default="")
    parser.add_argument("--transaction", default="")
    args = parser.parse_args(argv)

    columns, rows = read_rows(args.csv_file)
    missing = [c for c in REQUIRED_COLUMNS if c not in columns]
    if missing:
        print("Missing columns: " + ", ".join(missing))
        print("The check needs every column listed in references/export-format.md.")
        return 2

    environments = sorted({r["Environment"] for r in rows})
    print(f"File: {args.csv_file}")
    print(f"Rows: {len(rows)}")
    print("Environments in this file: " + (", ".join(e or "(blank)" for e in environments)))
    if len(environments) > 1:
        print("More than one environment: each one is checked on its own below. "
              "This check does not compare environments.")

    for environment in environments:
        env_rows = [r for r in rows if r["Environment"] == environment]
        print()
        print(f"== Environment: {environment or '(not stated)'} "
              f"({'production' if is_production(environment) else 'treated as non-production'})")
        print("Rows:")
        for row in env_rows:
            cond = f", condition {row['ConditionOrder']}: {row['ConditionSummary']}" if row["ConditionOrder"] else ""
            acct = f" {row['Account']}" if row["Account"] else ""
            print(f"  {row['Company']} / {row['DocumentType']} / {row['Level']}{acct} / "
                  f"{row['OriginalOrCopy']}{cond}: {describe(row)}")
        if args.company and args.document:
            print()
            print("\n".join(resolve(env_rows, args.company, args.document, args.account, args.transaction)))
        print()
        flags = flags_for(env_rows)
        print(f"Flags ({len(flags)}):")
        for code, where, detail in flags:
            print(f"  [{code}] {where}: {mask(detail)}")
        if not flags:
            print("  none")
    return 0


if __name__ == "__main__":
    sys.exit(main())

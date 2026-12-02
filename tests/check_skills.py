"""Checks that every skill in skills/ is well formed, that every sample export
has the documented columns and expected findings, and that the bundled
script prints the expected flags for each sample.

Run from the repository folder:

    python3 tests/check_skills.py            # offline checks
    python3 tests/check_skills.py --online   # also checks every link opens

Needs only Python 3.9 or later, no extra packages.
"""

import csv
import re
import subprocess
import sys
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
ONLINE = "--online" in sys.argv
OWN_REPO_URL = "https://github.com/DynAax-AB/dynaax-d365fo-print-management"
SKILL = SKILLS / "print-management-analyzer"
SCRIPT = SKILL / "scripts" / "check_print_setup.py"
SAMPLES = ROOT / "samples"
EXPECTED = SAMPLES / "expected-findings.md"

REQUIRED_SECTIONS = [
    "## When to use this skill",
    "## Ask these first",
    "## How to work through it",
    "## How to answer",
    "## When to hand over to a person",
    "## Ground rules",
    "## Further reading (Microsoft Learn)",
]
NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_PATTERN = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")
ALLOWED_LINK_HOST = "https://learn.microsoft.com/"
REQUIRED_COLUMNS = [
    "Environment", "Company", "Module", "DocumentType", "Level", "Account",
    "OriginalOrCopy", "ReportFormat", "Destination", "Copies", "FooterText",
    "Stop", "ConditionOrder", "ConditionSummary",
]
OPTIONAL_COLUMNS = {"EmailTo", "Description"}
LEVELS = {"Module", "Account", "Transaction"}
FLAG_CODES = {
    "ACCOUNT-OVERRIDE", "BLANK-OVERRIDE", "STOP-SET", "MISSING-DEFAULT",
    "UNREACHABLE-CONDITION", "NONPROD-OUTBOUND", "COPY-FORMAT-DIFFERS",
    "FORMAT-DIFFERS-ACROSS-COMPANIES",
}
EXPECTATION_PARTS = [
    "**Scenario:**", "**Effective setting:**", "**Resolution path:**",
    "**Must find:**", "**Must not:**", "**Script flags:**",
]
TEXT_FILES = ("*.md", "*.py", "*.csv", "*.json", "*.yml")


def skill_dirs():
    return sorted(p for p in SKILLS.iterdir() if p.is_dir())


def parse_frontmatter(text):
    """Reads the simple YAML used in SKILL.md: top-level keys plus one nested map."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with a '---' frontmatter line")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise ValueError("frontmatter has no closing '---' line") from exc

    data, current_map = {}, None
    for line in lines[1:end]:
        if not line.strip():
            continue
        key, _, value = line.strip().partition(":")
        value = value.strip().strip('"')
        if line.startswith((" ", "\t")):
            if current_map is None:
                raise ValueError(f"indented line outside a map: {line!r}")
            current_map[key] = value
        elif value:
            data[key], current_map = value, None
        else:
            current_map = data[key] = {}
    return data, "\n".join(lines[end + 1 :])


def links_in(path):
    return LINK_PATTERN.findall(path.read_text(encoding="utf-8"))


def repo_files():
    for pattern in TEXT_FILES:
        for path in ROOT.rglob(pattern):
            if not {".git", "dist", "__pycache__"} & set(path.parts):
                yield path


class SkillChecks(unittest.TestCase):
    def test_there_are_skills(self):
        self.assertTrue(skill_dirs(), "no skill folders found under skills/")

    def test_frontmatter(self):
        for folder in skill_dirs():
            with self.subTest(skill=folder.name):
                meta, _ = parse_frontmatter((folder / "SKILL.md").read_text(encoding="utf-8"))
                name = meta.get("name", "")
                self.assertEqual(name, folder.name, "name must match the folder name")
                self.assertRegex(name, NAME_PATTERN)
                self.assertLessEqual(len(name), 64)

                description = meta.get("description", "")
                self.assertTrue(description, "description is missing")
                self.assertLessEqual(len(description), 1024, "description is too long")
                self.assertNotRegex(description, r"[<>]", "description must not contain < or >")

                self.assertEqual(meta.get("license"), "MIT")
                extra = meta.get("metadata", {})
                self.assertIsInstance(extra, dict, "metadata must be a map")
                status = extra.get("status", "")
                self.assertTrue(
                    status.startswith("draft") or status == "reviewed",
                    f"status must start with 'draft' or be 'reviewed', got {status!r}",
                )
                self.assertTrue(extra.get("checked-against"), "checked-against is missing")

    def test_body(self):
        for folder in skill_dirs():
            with self.subTest(skill=folder.name):
                text = (folder / "SKILL.md").read_text(encoding="utf-8")
                meta, body = parse_frontmatter(text)
                for heading in REQUIRED_SECTIONS:
                    self.assertIn(heading, body, f"missing section {heading!r}")
                self.assertLess(len(text.splitlines()), 500, "keep SKILL.md under 500 lines")
                if meta["metadata"]["status"].startswith("draft"):
                    self.assertIn("**Draft: Nurlin to review.**", body, "draft banner missing")

    def test_referenced_files_exist(self):
        for folder in skill_dirs():
            with self.subTest(skill=folder.name):
                text = (folder / "SKILL.md").read_text(encoding="utf-8")
                for ref in re.findall(r"`((?:references|scripts)/[\w./-]+)`", text):
                    self.assertTrue((folder / ref).is_file(), f"{ref} is mentioned but missing")

    def test_test_questions(self):
        for folder in skill_dirs():
            with self.subTest(skill=folder.name):
                path = folder / "test-questions.md"
                self.assertTrue(path.is_file(), "test-questions.md is missing")
                questions = re.split(r"^### ", path.read_text(encoding="utf-8"), flags=re.M)[1:]
                self.assertTrue(3 <= len(questions) <= 5, f"need 3-5 questions, found {len(questions)}")
                for question in questions:
                    self.assertIn("Must cover:", question, f"no 'Must cover:' under {question.splitlines()[0]!r}")

    def test_skill_links_point_to_learn(self):
        for path in SKILLS.rglob("*.md"):
            for url in links_in(path):
                with self.subTest(file=str(path.relative_to(ROOT)), url=url):
                    self.assertTrue(url.startswith(ALLOWED_LINK_HOST), "skills link only to Microsoft Learn")
                    self.assertNotIn("?", url, "drop tracking or context parameters from links")

    def test_no_long_dashes(self):
        for path in repo_files():
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertNotIn("\u2014", text, "use commas, colons or parentheses instead of em dashes")
                self.assertNotIn("\u2013", text, "use a hyphen or 'to' instead of en dashes")

    @unittest.skipUnless(ONLINE, "run with --online to check links")
    def test_links_open(self):
        urls = sorted({u for p in ROOT.rglob("*.md") if ".git" not in p.parts for u in links_in(p)})
        urls = [u for u in urls if "..." not in u and "<" not in u]
        # Links to this repo's own GitHub pages (badges, Actions) only open
        # once the repo is public, so they're left out.
        urls = [u for u in urls if not u.startswith(OWN_REPO_URL)]
        for url in urls:
            with self.subTest(url=url):
                request = urllib.request.Request(url, headers={"User-Agent": "skill-link-check"})
                try:
                    with urllib.request.urlopen(request, timeout=20) as response:
                        self.assertEqual(response.status, 200)
                except urllib.error.HTTPError as err:
                    self.fail(f"HTTP {err.code}")


def expected_sections():
    """Returns {sample file name: section text} from expected-findings.md."""
    parts = re.split(r"^## ", EXPECTED.read_text(encoding="utf-8"), flags=re.M)[1:]
    return {p.splitlines()[0].strip(): p for p in parts}


def sample_files():
    return sorted(SAMPLES.glob("*.csv"))


def script_flags(sample):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(sample)],
        capture_output=True, text=True, check=True,
    )
    return set(re.findall(r"^\s+\[([A-Z-]+)\]", result.stdout, flags=re.M)), result.stdout


class SampleChecks(unittest.TestCase):
    def test_every_sample_has_expectations(self):
        sections = expected_sections()
        names = [s.name for s in sample_files()]
        self.assertTrue(names, "no sample CSV files found")
        self.assertEqual(sorted(sections), names, "samples and expected-findings.md differ")

    def test_expectations_are_complete(self):
        for name, section in expected_sections().items():
            with self.subTest(sample=name):
                for part in EXPECTATION_PARTS:
                    self.assertIn(part, section, f"{part} missing")
                flags = re.search(r"\*\*Script flags:\*\* (.+)", section).group(1)
                for code in [f.strip() for f in flags.split(",")]:
                    self.assertIn(code, FLAG_CODES | {"none"})

    def test_samples_have_the_documented_columns(self):
        for sample in sample_files():
            with self.subTest(sample=sample.name):
                with sample.open(newline="", encoding="utf-8") as handle:
                    reader = csv.DictReader(handle)
                    columns = reader.fieldnames or []
                    rows = list(reader)
                self.assertEqual(columns[: len(REQUIRED_COLUMNS)], REQUIRED_COLUMNS,
                                 "the required columns must come first, in the documented order")
                self.assertLessEqual(set(columns[len(REQUIRED_COLUMNS):]), OPTIONAL_COLUMNS,
                                     "unknown extra column")
                self.assertTrue(rows, "sample has no rows")
                self.assertEqual(len({r["Environment"] for r in rows}), 1,
                                 "a sample holds one environment only")
                for row in rows:
                    self.assertIn(row["Level"], LEVELS)
                    self.assertIn(row["Stop"], {"Yes", "No"})
                    if row["Level"] == "Module":
                        self.assertFalse(row["Account"], "module-level rows have no account")

    def test_columns_are_documented(self):
        text = (SKILL / "references" / "export-format.md").read_text(encoding="utf-8")
        for column in REQUIRED_COLUMNS + sorted(OPTIONAL_COLUMNS):
            with self.subTest(column=column):
                self.assertIn(f"| {column} |", text)

    def test_script_flags_match_expectations(self):
        sections = expected_sections()
        for sample in sample_files():
            with self.subTest(sample=sample.name):
                line = re.search(r"\*\*Script flags:\*\* (.+)", sections[sample.name]).group(1)
                expected = {f.strip() for f in line.split(",")} - {"none"}
                found, _ = script_flags(sample)
                self.assertEqual(found, expected)

    def test_script_masks_email_addresses(self):
        for sample in sample_files():
            with self.subTest(sample=sample.name):
                _, output = script_flags(sample)
                self.assertNotRegex(output, r"[A-Za-z0-9._%+-]+@", "email local part shown")


def report_review_markers():
    markers = []
    for path in sorted(ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if "REVIEW:" in line and "<!--" in line:
                markers.append(f"  {path.relative_to(ROOT)}:{number}")
    if markers:
        print(f"\n{len(markers)} REVIEW notes still open:")
        print("\n".join(markers))


if __name__ == "__main__":
    argv = [a for a in sys.argv if a != "--online"]
    result = unittest.main(argv=argv, exit=False, verbosity=2).result
    report_review_markers()
    sys.exit(0 if result.wasSuccessful() else 1)

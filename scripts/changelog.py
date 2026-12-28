#!/usr/bin/env python3
"""Changelog fragments (#52).

Every task branch used to add its line under ``## [Unreleased]`` in CHANGELOG.md, so
two branches heading for ``develop`` always touched the same lines and conflicted.
Now each branch writes its entry in a file of its own under ``changelog.d/``, and the
release cut gathers them into the version's section.

    changelog.d/<issue>-<short-description>.md
        ---
        type: Fixed        (Added | Changed | Deprecated | Removed | Fixed | Security)
        ---
        - **What changed, for whoever uses the bar**
          ([#52](https://github.com/regisdias/claude-code-statusline/issues/52)). Why.

Usage:
    python3 scripts/changelog.py new [--type Fixed]   the current branch's fragment
    python3 scripts/changelog.py list                 fragments waiting for the cut
    python3 scripts/changelog.py check                what CI and the pre-push hook run
    python3 scripts/changelog.py release <x.y.z> [--date YYYY-MM-DD]
        the cut: CHANGELOG section + CCSL_VERSION in both scripts, fragments deleted

Standard library only, so it runs anywhere python3 does. The reasoning is in
claude-code-statusline-vault/decisions/changelog-fragments.md.
"""
import datetime
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = ["Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"]
UNRELEASED = "## [Unreleased]"
ISSUES = "https://github.com/regisdias/claude-code-statusline/issues"


def paths(root=ROOT):
    return {
        "changelog": os.path.join(root, "CHANGELOG.md"),
        "fragments": os.path.join(root, "changelog.d"),
        "sh": os.path.join(root, "statusline-command.sh"),
        "ps1": os.path.join(root, "statusline-command.ps1"),
    }


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def fragment_names(root=ROOT):
    d = paths(root)["fragments"]
    if not os.path.isdir(d):
        return []
    return sorted(f for f in os.listdir(d) if f.endswith(".md") and f != "README.md")


def parse_fragment(text):
    """{'type', 'body'} of a fragment, or {'error'}."""
    text = text.replace("\r\n", "\n")
    m = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*\n?(.*)$", text, re.S)
    if not m:
        return {"error": "missing the header (--- type: ... ---)"}
    t = re.search(r"^type:[ \t]*(.+?)[ \t]*$", m.group(1), re.M)
    kind = t.group(1) if t else ""
    if kind not in TYPES:
        return {"error": 'type "%s" is not one of %s' % (kind, ", ".join(TYPES))}
    body = m.group(2).strip()
    if not body:
        return {"error": "no entry below the header"}
    if not body.startswith("- "):
        return {"error": 'the entry starts with "- ", like a CHANGELOG bullet'}
    return {"type": kind, "body": body}


def unreleased_span(text):
    """(start, end) of the Unreleased section, end being the next '## [' heading."""
    start = text.find(UNRELEASED)
    if start < 0:
        return None
    nxt = text.find("\n## [", start + len(UNRELEASED))
    return start, (len(text) if nxt < 0 else nxt + 1)


def direct_entries(text):
    """Lines that are changelog entries written straight under Unreleased."""
    span = unreleased_span(text)
    if not span:
        return []
    section = text[span[0]:span[1]].split("\n")[1:]
    return [l for l in section if re.match(r"^(### |\s*[-*] )", l)]


def check(root=ROOT):
    p = paths(root)
    problems = []
    for name in fragment_names(root):
        r = parse_fragment(read(os.path.join(p["fragments"], name)))
        if "error" in r:
            problems.append("changelog.d/%s: %s" % (name, r["error"]))
    text = read(p["changelog"])
    if not unreleased_span(text):
        problems.append('CHANGELOG.md: the "%s" section is missing' % UNRELEASED)
    for line in direct_entries(text):
        problems.append(
            "CHANGELOG.md: entry written directly under [Unreleased]: %r — move it to a "
            "fragment (python3 scripts/changelog.py new); only the release cut writes there"
            % line.strip()[:70])
    return problems


def version_key(v):
    return tuple(int(x) for x in v.split("."))


def latest_version(text):
    m = re.search(r"^## \[(\d+\.\d+\.\d+)\]", text, re.M)
    return m.group(1) if m else None


def release_changelog(text, version, date, fragments):
    """The CHANGELOG with a new version section built from the fragments."""
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("version must be x.y.z, got %r" % version)
    if "## [%s]" % version in text:
        raise ValueError("CHANGELOG.md already has %s" % version)
    latest = latest_version(text)
    if latest and version_key(version) <= version_key(latest):
        raise ValueError("%s is not newer than %s" % (version, latest))
    if direct_entries(text):
        raise ValueError("entries written directly under [Unreleased]; move them to fragments first")
    if not fragments:
        raise ValueError("nothing to release: changelog.d/ has no fragment")
    span = unreleased_span(text)
    if not span:
        raise ValueError('CHANGELOG.md has no "%s" section' % UNRELEASED)
    by_type = {}
    for f in fragments:
        by_type.setdefault(f["type"], []).append(f["body"])
    blocks = ["### %s\n\n%s\n" % (t, "\n\n".join(by_type[t])) for t in TYPES if t in by_type]
    section = "## [%s] — %s\n\n%s\n" % (version, date, "\n".join(blocks))
    head = text[span[0]:span[1]].rstrip("\n") + "\n\n"
    return text[:span[0]] + head + section + text[span[1]:]


def stamp(text, version, pattern):
    new, n = re.subn(pattern, lambda m: m.group(1) + version + m.group(2), text, count=1, flags=re.M)
    if n != 1:
        raise ValueError("CCSL_VERSION not found")
    return new


SH_VERSION = r'^(CCSL_VERSION=")[^"]*(")'
PS1_VERSION = r"^(\$CCSL_VERSION = ')[^']*(')"


def release(version, date, root=ROOT):
    p = paths(root)
    names = fragment_names(root)
    fragments = []
    for name in names:
        r = parse_fragment(read(os.path.join(p["fragments"], name)))
        if "error" in r:
            raise ValueError("changelog.d/%s: %s" % (name, r["error"]))
        fragments.append(r)
    # Everything is computed before anything is written: a failure leaves the tree as it was.
    changelog = release_changelog(read(p["changelog"]), version, date, fragments)
    sh = stamp(read(p["sh"]), version, SH_VERSION)
    ps1 = stamp(read(p["ps1"]), version, PS1_VERSION)  # newline="" keeps the CRLF; utf-8 keeps the BOM
    write(p["changelog"], changelog)
    write(p["sh"], sh)
    write(p["ps1"], ps1)
    for name in names:
        os.remove(os.path.join(p["fragments"], name))
    return names


def current_branch(root=ROOT):
    try:
        return subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=root,
                                       stderr=subprocess.DEVNULL, universal_newlines=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def fragment_template(branch, kind=None):
    prefix, _, rest = branch.partition("/")
    name = re.sub(r"[^\w.-]+", "-", rest or branch or "change").strip("-") or "change"
    if kind is None:
        kind = {"feat": "Added", "fix": "Fixed"}.get(prefix, "Changed")
    issue = re.match(r"(\d+)-", name)
    ref = " ([#%s](%s/%s))" % (issue.group(1), ISSUES, issue.group(1)) if issue else ""
    body = "---\ntype: %s\n---\n- **What changed, for whoever uses the bar**%s. Why it changed.\n" % (kind, ref)
    return name + ".md", body


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    action, rest = argv[0], argv[1:]

    def option(name):
        if name in rest:
            i = rest.index(name)
            if i + 1 >= len(rest):
                raise SystemExit("%s needs a value" % name)
            value = rest[i + 1]
            del rest[i:i + 2]
            return value
        return None

    p = paths()
    if action == "check":
        problems = check()
        if problems:
            print("changelog: %d problem(s)" % len(problems))
            for x in problems:
                print("  " + x)
            return 1
        print("changelog: ok (%d fragment(s) waiting for the release)" % len(fragment_names()))
        return 0
    if action == "list":
        for name in fragment_names():
            print("changelog.d/" + name)
        return 0
    if action == "new":
        kind = option("--type")
        if kind is not None and kind not in TYPES:
            print("type must be one of " + ", ".join(TYPES), file=sys.stderr)
            return 2
        name, body = fragment_template(current_branch(), kind)
        os.makedirs(p["fragments"], exist_ok=True)
        target = os.path.join(p["fragments"], name)
        if os.path.exists(target):
            print("already exists: changelog.d/" + name)
            return 0
        write(target, body)
        print("created changelog.d/%s — write the entry, then commit it with the change" % name)
        return 0
    if action == "release":
        date = option("--date") or datetime.date.today().isoformat()
        if len(rest) != 1:
            print("usage: changelog.py release <x.y.z> [--date YYYY-MM-DD]", file=sys.stderr)
            return 2
        try:
            names = release(rest[0], date)
        except ValueError as e:
            print("release refused: %s" % e, file=sys.stderr)
            return 1
        print("CHANGELOG.md: [%s] — %s from %d fragment(s); CCSL_VERSION stamped in both scripts"
              % (rest[0], date, len(names)))
        print("commit it as: chore(release): stamp v%s" % rest[0])
        return 0
    print("unknown action: %s (new, list, check, release)" % action, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

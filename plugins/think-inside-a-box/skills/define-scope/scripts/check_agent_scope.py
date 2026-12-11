#!/usr/bin/env python3
"""Validate a <name>-agent-scope.md file against the scope format (references/agent-scope-format.md).

Usage:
  python check_agent_scope.py <scope-file> [--parent <parent-box-file>]
  python check_agent_scope.py <scope-file> --previous <old-version-of-same-box>   # also print what changed
  python check_agent_scope.py --hash <file>          # print the 8-char hash used in `extends:`

Exit code 0 = no errors (warnings may be printed), 1 = errors, 2 = file refused.
Read-only, standard library only. Run with `python -I` so no code is loaded from the
script's folder, the working directory or PYTHON* environment variables.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

SECTIONS = [
    "HARD constraints", "1 Context", "2 Practices", "3 Thinking",
    "4 Boundaries", "5 Harness", "6 Escalation", "7 Traces",
]
OPTIONAL_SECTIONS = ["8 Exceptions"]  # optional, after Traces
SECTION_CODE = {
    "HARD constraints": "H", "1 Context": "CTX", "2 Practices": "PRC",
    "3 Thinking": "THK", "4 Boundaries": "BND", "5 Harness": "HRN", "6 Escalation": "ESC",
    "8 Exceptions": "EXC",
}
REQUIRED_META = ["name", "extends", "owner", "updated", "targets"]
RULE_RE = re.compile(r"^- (?:(?P<prefix>[a-z0-9-]+)/)?(?P<code>H|CTX|PRC|THK|BND|HRN|ESC|EXC)-(?P<num>\d+)\s+(?P<body>.*)$")
FACT_RE = re.compile(r"^[a-z][a-z0-9-]*:\s*\S")
SUBLABELS = {"shared:", "solve:", "review:"}
LINE_WARN, LINE_MAX, HARD_MAX, OWN_PER_LAYER, EXC_MAX = 120, 160, 10, 7, 10
# exception body: "<target rule ID or fact key>: what applies instead. — reason | until: condition"
EXC_RE = re.compile(r"^(?P<target>(?:[a-z0-9-]+/)?(?:H|CTX|PRC|THK|BND|HRN|ESC)-\d+|[a-z][a-z0-9-]*):\s+\S")
UNTIL_RE = re.compile(r"\|\s*until:\s*\S")
RULE_CHARS = 180
MAX_BYTES = 256 * 1024  # a scope is ~10 KB; anything far larger is not a scope
CTRL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")  # terminal escapes, bidi overrides
FILLER_RE = re.compile(r"\b(please|try to|make sure|be sure to|where possible|if possible|it is important|should|always ensure|in order to|basically|note that)\b", re.I)


class Refused(Exception):
    pass


def read_scope(path):
    """Read a scope file, refusing anything that is not a small, regular *-agent-scope.md file.

    The name check keeps the script from being pointed at secrets (.env, keys) and
    echoing their lines in error messages.
    """
    p = Path(path)
    if not p.name.endswith("-agent-scope.md"):
        raise Refused(f"not a scope file (must be named *-agent-scope.md): {p.name}")
    if p.is_symlink() or not p.is_file():
        raise Refused(f"not a regular file: {p.name}")
    if p.stat().st_size > MAX_BYTES:
        raise Refused(f"file larger than {MAX_BYTES} bytes: {p.name}")
    data = p.read_bytes().replace(b"\r\n", b"\n")
    try:
        return data, data.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused(f"not valid UTF-8: {p.name}")


def safe(text):
    """Strip control characters so scope content cannot drive the terminal when printed."""
    return CTRL_RE.sub("?", text)


def file_hash(path):
    return hashlib.sha256(read_scope(path)[0]).hexdigest()[:8]


def parse(path):
    text = read_scope(path)[1]
    lines = text.split("\n")
    meta, body_start = {}, 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                body_start = i + 1
                break
            if ":" in lines[i]:
                k, v = lines[i].split(":", 1)
                meta[k.strip()] = v.split("#", 1)[0].strip()
    sections, order, current = {}, [], None
    for ln in lines[body_start:]:
        if ln.startswith("## "):
            current = ln[3:].strip()
            order.append(current)
            sections[current] = []
        elif current is not None and ln.strip():
            sections[current].append(ln.rstrip())
    return meta, order, sections, len([l for l in lines if l.strip()])


def rules_of(sections):
    out = {}
    for sec, lines in sections.items():
        for ln in lines:
            m = RULE_RE.match(ln)
            if m:
                rid = (m["prefix"] + "/" if m["prefix"] else "") + f"{m['code']}-{m['num']}"
                out[rid] = (sec, m, ln)
    return out


def changes(path, previous):
    """Rule and fact changes from `previous` to `path`, HARD first. Informational: never an error."""
    def facts(sections):
        return {ln.split(":", 1)[0]: ln.split(":", 1)[1].strip()
                for sec, lines in sections.items() for ln in lines
                if FACT_RE.match(ln) and not RULE_RE.match(ln)}
    _, _, new_sec, _ = parse(path)
    _, _, old_sec, _ = parse(previous)
    new, old = rules_of(new_sec), rules_of(old_sec)
    rank = lambda rid: (0 if rid.split("/")[-1].startswith("H-") else 1, rid)
    out = []
    for rid in sorted(set(new) | set(old), key=rank):
        tag = "HARD " if rank(rid)[0] == 0 else ""
        if rid not in old:
            out.append(f"{tag}added    {rid} {new[rid][1]['body']}")
        elif rid not in new:
            out.append(f"{tag}removed  {rid} {old[rid][1]['body']}")
        elif new[rid][1]["body"].strip() != old[rid][1]["body"].strip():
            out.append(f"{tag}changed  {rid} {new[rid][1]['body']}")
            out.append(f"     was  {rid} {old[rid][1]['body']}")
    nf, of = facts(new_sec), facts(old_sec)
    for k in sorted(set(nf) | set(of)):
        if nf.get(k) != of.get(k):
            out.append(f"fact     {k}: {of.get(k, '(none)')} -> {nf.get(k, '(none)')}")
    return out


def check(path, parent=None):
    errors, warns = [], []
    meta, order, sections, n_lines = parse(path)
    name = meta.get("name", "")

    for k in REQUIRED_META:
        if not meta.get(k):
            errors.append(f"frontmatter: missing '{k}'")
    if name and Path(path).name != f"{name}-agent-scope.md":
        errors.append(f"file name should be '{name}-agent-scope.md' (got '{Path(path).name}')")
    if name and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        errors.append(f"name '{name}' must be lowercase-kebab")

    expected = SECTIONS + [s for s in OPTIONAL_SECTIONS if s in order]
    if order != expected:
        missing = [s for s in SECTIONS if s not in order]
        extra = [s for s in order if s not in expected]
        if missing:
            errors.append(f"missing sections: {missing}")
        if extra:
            errors.append(f"unknown sections: {extra}")
        if not missing and not extra:
            errors.append(f"sections out of order; expected {expected}")
    if order and order[0] != "HARD constraints":
        errors.append("'## HARD constraints' must be the first section")

    if n_lines > LINE_MAX:
        errors.append(f"scope has {n_lines} non-empty lines (ceiling {LINE_MAX}); trim or split")
    elif n_lines > LINE_WARN:
        warns.append(f"scope has {n_lines} non-empty lines (budget ~{LINE_WARN})")

    seen, own_count, hard_count, trace_refs, exceptions = set(), {}, 0, set(), []
    for sec in expected:
        for ln in sections.get(sec, []):
            if sec == "7 Traces":
                if ln.startswith("file:"):
                    continue
                if not re.match(r"^- [A-Z][^:]*:\s*\S", ln):
                    errors.append(f"[Traces] not '- Field: description': {ln}")
                continue
            m = RULE_RE.match(ln)
            own = not (m and m["prefix"])  # inherited lines are verbatim; only own lines are style-checked
            if own and (m or FACT_RE.match(ln)):
                f = FILLER_RE.search(ln)
                if f:
                    warns.append(f"filler '{f.group(0)}' (apply the cut test): {ln[:90]}")
                if m and len(m["body"]) > RULE_CHARS:
                    warns.append(f"rule over {RULE_CHARS} chars; split or link a doc: {ln[:60]}...")
            if not m:
                if FACT_RE.match(ln) or ln.strip() in SUBLABELS:
                    continue
                errors.append(f"[{sec}] not a rule, fact or sub-label (no prose allowed): {ln[:90]}")
                continue
            rid = (m["prefix"] + "/" if m["prefix"] else "") + f"{m['code']}-{m['num']}"
            if rid in seen:
                errors.append(f"duplicate rule ID {rid}")
            seen.add(rid)
            if m["code"] != SECTION_CODE[sec]:
                errors.append(f"{rid} is in '{sec}' but its code belongs to another section"
                              + (" (HARD rules live only in HARD constraints)" if m["code"] == "H" or sec == "HARD constraints" else ""))
            body = m["body"]
            is_override = body.startswith("override:")
            if is_override and m["code"] == "H":
                errors.append(f"{rid}: HARD rules cannot be overridden")
            if is_override and not m["prefix"]:
                errors.append(f"{rid}: only inherited rules can be overridden")
            if " — " not in body:
                errors.append(f"{rid}: missing ' — reason'")
            if m["code"] == "THK" and not is_override:
                t = re.search(r"\|\s*trace:\s*(.+)$", body)
                if not t:
                    errors.append(f"{rid}: thinking rule needs '| trace: <Field>'")
                else:
                    trace_refs.add(t.group(1).strip())
            if m["code"] == "EXC" and not is_override:
                exceptions.append((rid, m["prefix"], body))
            if m["code"] == "H":
                hard_count += 1
            if not m["prefix"]:
                own_count[sec] = own_count.get(sec, 0) + 1

    # exceptions: target exists and is not HARD; until: is required
    all_rules = rules_of(sections)
    fact_keys = {ln.split(":", 1)[0] for sec in sections for ln in sections[sec]
                 if FACT_RE.match(ln) and not RULE_RE.match(ln)}
    for rid, prefix, body in exceptions:
        t = EXC_RE.match(body)
        if not t:
            errors.append(f"{rid}: exception must start with the rule ID or fact key it applies to ('PRC-2: ...')")
            continue
        target = t["target"]
        if re.search(r"-\d+$", target):
            if "/" not in target and prefix:
                target = f"{prefix}/{target}"  # an inherited exception names rules of its own scope
            if target not in all_rules:
                errors.append(f"{rid}: target {target} is not a rule in this scope")
            elif target.split("/")[-1].startswith("H-"):
                errors.append(f"{rid}: HARD rules have no exceptions; move {target} out of HARD instead")
        elif target not in fact_keys:
            errors.append(f"{rid}: target fact '{target}' is not in this scope")
        if not UNTIL_RE.search(body):
            errors.append(f"{rid}: exception needs '| until: <event or date>'")
    own_exc = [e for e in exceptions if not e[1]]
    if len(own_exc) > EXC_MAX:
        warns.append(f"{len(own_exc)} own exceptions (budget {EXC_MAX}); make lasting ones rule changes")

    if hard_count > HARD_MAX:
        warns.append(f"{hard_count} HARD rules (budget {HARD_MAX}); is each truly absolute?")
    for sec, c in own_count.items():
        if sec not in ("HARD constraints", "8 Exceptions") and c > OWN_PER_LAYER:
            warns.append(f"'{sec}' has {c} own rules (budget {OWN_PER_LAYER})")

    trace_fields = {re.match(r"^- ([^:]+):", l).group(1).strip()
                    for l in sections.get("7 Traces", []) if re.match(r"^- ([^:]+):", l)}
    for t in sorted(trace_refs - trace_fields):
        errors.append(f"trace '{t}' is named by a THK rule but missing from '## 7 Traces'")

    # HARD ordering: inherited before own
    hard = [RULE_RE.match(l) for l in sections.get("HARD constraints", []) if RULE_RE.match(l)]
    seen_own = False
    for m in hard:
        if not m["prefix"]:
            seen_own = True
        elif seen_own:
            errors.append("inherited HARD rules must come before the scope's own HARD rules")
            break

    ext = meta.get("extends", "")
    if parent:
        pmeta, _, psec, _ = parse(parent)
        pname = pmeta.get("name", "")
        m = re.fullmatch(r"([a-z0-9-]+)@([0-9a-f]{8}|unverified)", ext)
        if not m:
            errors.append(f"extends should be '{pname}@<hash>' (got '{ext}')")
        else:
            if m.group(1) != pname:
                errors.append(f"extends names '{m.group(1)}' but parent file is '{pname}'")
            if m.group(2) == "unverified":
                warns.append("STALE: extends is @unverified (written without Python); re-sync to set the hash")
            elif m.group(2) != file_hash(parent):
                warns.append(f"STALE: parent changed since this scope was generated "
                             f"(extends {m.group(2)}, parent now {file_hash(parent)}); re-sync")
        crules = rules_of(sections)
        for pid, (psec_name, pm, pline) in rules_of(psec).items():
            cid = pid if pm["prefix"] else f"{pname}/{pid}"
            if cid not in crules:
                errors.append(f"parent rule {pid} missing from child as {cid}")
                continue
            if pm["code"] == "H":
                if crules[cid][1]["body"].strip() != pm["body"].strip():
                    errors.append(f"inherited HARD rule {cid} was changed; HARD rules are copied verbatim")
    elif ext and ext != "none":
        warns.append("scope extends a parent; pass --parent to verify inheritance")

    return errors, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scope", nargs="?")
    ap.add_argument("--parent")
    ap.add_argument("--hash", dest="hash_file")
    ap.add_argument("--previous", help="older version of the same scope; prints what changed")
    a = ap.parse_args()
    # Windows pipes default to a legacy code page; force UTF-8 so output is stable and never crashes.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        if a.hash_file:
            print(file_hash(a.hash_file))
            return 0
        if not a.scope:
            ap.error("scope file required")
        errors, warns = check(a.scope, a.parent)
        diff = changes(a.scope, a.previous) if a.previous else None
    except Refused as e:
        print(f"REFUSED {safe(str(e))}")
        return 2
    except OSError as e:
        print(f"REFUSED cannot read file: {safe(e.strerror or type(e).__name__)}")
        return 2
    if diff is not None:
        print("CHANGES (vs previous)" if diff else "CHANGES none")
        for line in diff:
            print(f"  {safe(line)}")
    for w in warns:
        print(f"WARN  {safe(w)}")
    for e in errors:
        print(f"ERROR {safe(e)}")
    print(f"{'FAIL' if errors else 'OK'}: {len(errors)} error(s), {len(warns)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

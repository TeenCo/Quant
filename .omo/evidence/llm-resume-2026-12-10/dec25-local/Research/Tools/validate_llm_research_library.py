"""Strict, dependency-free validation for authored LLM research records."""
# allow: SIZE_OK -- Global audit owns one shared record index. The assigned file
# scope permits only the parser helper; inventory/approval modules are out of scope.

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from dataclasses import asdict
from decimal import Decimal
from graphlib import CycleError, TopologicalSorter
from pathlib import Path
from typing import Final

from llm_research_record_format import (
    CaptureExclusion, Diagnostic, Record, REF_RE, RELATIONS, ResolutionFailure,
    SENTINELS, capture_exclusion, identity_type, parse_record, path_key, safe_relative,
)
from llm_research_staged_paths import check_staged_allowlist

INVENTORY_COLUMNS: Final = (
    "path", "title", "folder", "disposition", "target_record_ids",
    "rationale", "links_to_preserve", "migration_status",
)
DISPOSITIONS: Final = {"retain", "split", "merge", "refresh", "append_only"}
RAW_DIRS: Final = {"lse_catalog_snapshot", "lse_daily_series", "lse_reference_exports"}


def eligible_markdown(root: Path) -> tuple[Path, ...]:
    """List in-root Markdown files without traversing excluded or escaping paths."""
    resolved_root = root.resolve()
    found: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.casefold() != ".md":
            continue
        relative = path.relative_to(root)
        if not path.resolve().is_relative_to(resolved_root):
            continue
        if any(part in {".obsidian", "_generated"} for part in relative.parts):
            continue
        if any(relative.parts[index:index + 2] == ("Tests", "fixtures") for index in range(len(relative.parts) - 1)):
            continue
        if any(part in RAW_DIRS for part in relative.parts):
            continue
        found.append(path)
    return tuple(sorted(found, key=lambda item: item.relative_to(root).as_posix()))


def _inventory(root: Path, eligible: tuple[Path, ...]) -> list[Diagnostic]:
    file = root / "Data" / "LLM research library inventory.csv"
    if not file.exists() and not file.is_symlink():
        return []
    if not file.resolve().is_relative_to(root.resolve()):
        return [Diagnostic(str(file), "", "inventory", "inventory path escapes root")]
    issues: list[Diagnostic] = []
    expected = {p.relative_to(root).as_posix() for p in eligible}
    seen: set[str] = set()
    try:
        with file.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            if tuple(reader.fieldnames or ()) != INVENTORY_COLUMNS:
                return [Diagnostic(file.relative_to(root).as_posix(), "", "header", "inventory columns do not match the required contract")]
            for number, row in enumerate(reader, 2):
                if None in row or any(value is None for value in row.values()):
                    issues.append(Diagnostic(file.relative_to(root).as_posix(), "", "inventory", f"wrong CSV row width at line {number}"))
                    continue
                path = row["path"]
                if path in seen:
                    issues.append(Diagnostic(file.relative_to(root).as_posix(), "", "path", f"duplicate inventory row {path!r}"))
                seen.add(path)
                if not safe_relative(path) or not (root / path).resolve().is_relative_to(root.resolve()):
                    issues.append(Diagnostic(file.relative_to(root).as_posix(), "", "path", f"unsafe inventory path at line {number}: {path!r}"))
                if path not in expected:
                    issues.append(Diagnostic(file.relative_to(root).as_posix(), "", "path", f"inventory row is not an eligible Markdown path: {path!r}"))
                if row["disposition"] not in DISPOSITIONS:
                    issues.append(Diagnostic(file.relative_to(root).as_posix(), "", "disposition", f"invalid disposition at line {number}"))
                for required in ("title", "rationale", "migration_status"):
                    if not row[required].strip():
                        issues.append(Diagnostic(file.relative_to(root).as_posix(), "", required, f"required inventory value is empty at line {number}"))
                parent = Path(path).parent
                folder = "root" if parent == Path(".") else parent.as_posix()
                if row["folder"] != folder:
                    issues.append(Diagnostic(file.relative_to(root).as_posix(), "", "folder", "folder must equal path parent or root"))
                targets = row["target_record_ids"].split(";") if row["target_record_ids"] else []
                if (row["disposition"] in {"split", "merge"} and not targets) or any(identity_type(target) is None for target in targets) or len(targets) != len(set(targets)):
                    issues.append(Diagnostic(file.relative_to(root).as_posix(), "", "target_record_ids", f"split/merge requires target IDs; use unique full-type UUID4 IDs separated by semicolons"))
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        return [Diagnostic(file.relative_to(root).as_posix(), "", "inventory", f"cannot parse inventory CSV: {error}")]
    for path in sorted(expected - seen):
        issues.append(Diagnostic(file.relative_to(root).as_posix(), "", "path", f"missing inventory row for {path!r}"))
    return issues


def scan(root: Path, strict: bool = True, paths: tuple[Path, ...] = ()) -> tuple[tuple[Record, ...], tuple[Diagnostic, ...]]:
    """Audit globally; optional cwd-relative paths limit returned records only."""
    root = root.resolve()
    if not root.is_dir():
        return (), (Diagnostic(str(root), "", "root", "root must be an existing directory"),)
    eligible = eligible_markdown(root)
    problems: list[Diagnostic] = []
    scope = tuple(path.resolve() for path in paths)
    for path in scope:
        if not path.is_relative_to(root) or not path.exists():
            problems.append(Diagnostic(str(path), "", "paths", "audit path must exist within root; escaping paths are forbidden"))
    records: list[Record] = []
    collision_map: dict[str, list[str]] = defaultdict(list)
    for path in eligible:
        relative = path.relative_to(root).as_posix()
        if not safe_relative(relative):
            problems.append(Diagnostic(relative, "", "path", "unsafe vault-relative POSIX path"))
        collision_map[path_key(relative)].append(relative)
        try:
            if path.read_bytes().startswith((b"---", b"\xef\xbb\xbf---")):
                record, errors = parse_record(path, root)
                problems.extend(errors)
                if record is not None:
                    records.append(record)
        except OSError as error:
            problems.append(Diagnostic(relative, "", "", f"cannot inspect file: {error}"))
    for key, members in collision_map.items():
        if len(members) > 1:
            for member in members:
                problems.append(Diagnostic(member, "", "path", f"path collision {key!r}: {', '.join(sorted(members))}"))
    by_id: dict[str, list[Record]] = defaultdict(list)
    by_ref: dict[str, Record] = {}
    for record in records:
        record_id = record.values.get("record_id", "")
        if isinstance(record_id, str):
            by_id[record_id].append(record)
            by_ref[f"{record_id}@{record.revision_id}"] = record
    for record_id, matches in by_id.items():
        if len(matches) > 1:
            for record in matches:
                problems.append(Diagnostic(record.relative_path, record_id, "record_id", "duplicate authored record identity"))
    graph: dict[str, set[str]] = defaultdict(set)
    supersession: dict[str, set[str]] = defaultdict(set)
    for record in records:
        record_id = str(record.values.get("record_id", ""))
        kind = str(record.values.get("record_type", ""))
        tokens = [f"{name}|{ref}" for name, ref in record.references]
        if len(tokens) != len(set(tokens)):
            problems.append(Diagnostic(record.relative_path, record_id, "relations", "duplicate relation token"))
        targets: dict[str, list[Record]] = defaultdict(list)
        for relation, reference in record.references:
            target_id = reference.split("@", 1)[0]
            target_type = identity_type(target_id)
            source_types, target_types = RELATIONS[relation]
            if source_types is not None and kind not in source_types:
                problems.append(Diagnostic(record.relative_path, record_id, "relations", f"{relation} is not allowed from {kind}"))
            if target_types is not None and target_type not in target_types:
                problems.append(Diagnostic(record.relative_path, record_id, "relations", f"{relation} cannot target {target_type}"))
            if relation == "supersedes" and kind != target_type:
                problems.append(Diagnostic(record.relative_path, record_id, "relations", "supersedes must target the same record type"))
            if kind == "variable" and relation == "derived_from" and target_type not in {"dataset", "transformation"}:
                problems.append(Diagnostic(record.relative_path, record_id, "relations", "variable derived_from targets must be datasets or transformations"))
            if target_id == record_id:
                problems.append(Diagnostic(record.relative_path, record_id, "relations", "self-reference to containing record is prohibited"))
            target = by_ref.get(reference)
            if target is None:
                cause = ResolutionFailure.STALE if target_id in by_id else ResolutionFailure.MISSING
                problems.append(Diagnostic(record.relative_path, record_id, "relations", f"{cause}: unresolved {reference}", cause))
                continue
            targets[relation].append(target)
            graph[f"{record_id}@{record.revision_id}"].add(reference)
            if relation == "supersedes":
                supersession[record_id].add(target_id)
        if kind == "run_result" and len(targets["executes"]) == 1:
            specification = targets["executes"][0]
            if specification.values.get("specification_state") != "frozen":
                problems.append(Diagnostic(record.relative_path, record_id, "executes", "run_result must execute a frozen specification"))
            if len(targets["tests"]) == 1:
                spec_hypotheses = [ref for name, ref in specification.references if name == "tests"]
                run_hypotheses = [ref for name, ref in record.references if name == "tests"]
                if spec_hypotheses != run_hypotheses:
                    problems.append(Diagnostic(record.relative_path, record_id, "tests", "run_result tests reference must match the executed specification hypothesis"))
        if kind == "run_result" and record.values.get("execution_state") == "succeeded":
            outcome, _ = _signal_outcome(record, by_ref)
            declared = record.values.get("scientific_outcome")
            if outcome is not None and declared not in {outcome, "not_evaluated"}:
                problems.append(Diagnostic(record.relative_path, record_id, "scientific_outcome", f"declared {declared} conflicts with the exact executed signal rule and finding ({outcome})"))
        if kind == "approval":
            approved = [ref for name, ref in record.references if name == "approves"]
            reviewed = record.values.get("reviewed_revisions", [])
            if len(approved) == 1 and isinstance(reviewed, list) and approved[0] not in reviewed:
                problems.append(Diagnostic(record.relative_path, record_id, "reviewed_revisions", "approval must include its exact approved hypothesis revision"))
        _check_cardinality(record, problems)
        holdout = str(record.values.get("holdout_policy", "")).casefold()
        exposure = record.values.get("exposure_history", [])
        exposed = holdout == "exposed" or isinstance(exposure, list) and any(re.search(r"\bholdout (?:was )?(?:exposed|accessed|viewed)\b", token.casefold()) for token in exposure)
        if kind == "experiment_specification" and exposed:
            problems.append(Diagnostic(record.relative_path, record_id, "holdout_policy", "exposed holdout blocks confirmatory status"))
        for ref in record.values.get("reviewed_revisions", []) if isinstance(record.values.get("reviewed_revisions", []), list) else []:
            if ref.split("@", 1)[0] == record_id:
                problems.append(Diagnostic(record.relative_path, record_id, "reviewed_revisions", "self-reference to containing record is prohibited"))
            if ref not in by_ref:
                target_id = ref.split("@", 1)[0]
                cause = ResolutionFailure.STALE if target_id in by_id else ResolutionFailure.MISSING
                problems.append(Diagnostic(record.relative_path, record_id, "reviewed_revisions", f"{cause}: unresolved {ref}", cause))
            else:
                graph[f"{record_id}@{record.revision_id}"].add(ref)
    problems.extend(_check_cycles(graph, by_ref, "revision dependency cycle"))
    problems.extend(_check_cycles(supersession, {key: value[0] for key, value in by_id.items()}, "supersedes identity cycle"))
    approved: set[str] = set()
    blocked: dict[str, CaptureExclusion | ResolutionFailure] = {}
    for record in records:
        if record.values.get("record_type") == "approval" and record.values.get("decision") == "approved" and record.values.get("approval_validity") == "current":
            start = len(problems)
            refs = [ref for name, ref in record.references if name == "approves"]
            if _check_approval(record, by_ref, problems):
                approved.update(refs)
            elif (cause := next((item.cause for item in problems[start:] if item.cause is not None), None)) is not None:
                blocked.update(dict.fromkeys(refs, cause))
    for ref, record in by_ref.items():
        if record.values.get("research_stage") == "validated_edge" and ref not in approved:
            problems.append(Diagnostic(record.relative_path, str(record.values.get("record_id", "")), "research_stage", "validated_edge requires a current approval satisfying all gates and pinned to this exact hypothesis revision", blocked.get(ref)))
    if strict:
        problems.extend(_inventory(root, eligible))
    selected = tuple(record for record in records if not scope or any(record.path == path or record.path.is_relative_to(path) for path in scope))
    return selected, tuple(problems)


def _check_cycles(
    graph: dict[str, set[str]],
    records: dict[str, Record],
    label: str,
) -> list[Diagnostic]:
    """Report dependency cycles without a recursion-depth limit."""
    remaining = dict(graph)
    problems: list[Diagnostic] = []
    while remaining:
        try:
            TopologicalSorter(remaining).prepare()
        except CycleError as error:
            cycle = set(error.args[1])
            for member in sorted(cycle & records.keys()):
                record = records[member]
                problems.append(Diagnostic(record.relative_path, str(record.values.get("record_id", "")), "relations", label))
            remaining = {key: targets - cycle for key, targets in remaining.items() if key not in cycle}
        else:
            break
    return problems


def _check_cardinality(record: Record, problems: list[Diagnostic]) -> None:
    relations = defaultdict(list)
    for relation, target in record.references:
        relations[relation].append(target)
    requirements = {
        "source_revision": {"version_of": (1, 1)},
        "evidence_assessment": {"assesses": (1, 1), "based_on": (1, None), str(record.values.get("assessment_relation", "")): (1, 1)},
        "variable": {"derived_from": (1, None)},
        "transformation": {"derived_from": (1, None), "produces": (1, 1)},
        "experiment_specification": {"tests": (1, 1)},
        "run_result": {"executes": (1, 1), "tests": (1, 1)},
        "approval": {"approves": (1, 1)},
    }.get(str(record.values.get("record_type", "")), {})
    for name, (minimum, maximum) in requirements.items():
        count = len(relations[name])
        if count < minimum or maximum is not None and count > maximum:
            problems.append(Diagnostic(record.relative_path, str(record.values.get("record_id", "")), "relations", f"{name} requires {minimum}..{maximum or 'many'} target(s), found {count}"))
    if record.values.get("record_type") == "evidence_assessment":
        assessed = relations["assesses"]
        direction = str(record.values.get("assessment_relation", ""))
        if len(assessed) == 1 and direction in {"reports", "supports", "refutes"} and relations[direction] != assessed:
            problems.append(Diagnostic(record.relative_path, str(record.values.get("record_id", "")), "relations", f"{direction} must target its assessed claim revision"))
    if record.values.get("record_type") == "approval":
        refs = record.values.get("reviewed_revisions", [])
        if isinstance(refs, list):
            types = {ref.split("-", 1)[0] for ref in refs}
            for required in ("hypothesis", "experiment_specification", "run_result", "evidence_assessment"):
                if required not in types:
                    problems.append(Diagnostic(record.relative_path, str(record.values.get("record_id", "")), "reviewed_revisions", f"approval must review at least one {required} revision"))


def _signal_outcome(run: Record, by_ref: dict[str, Record]) -> tuple[str | None, str]:
    """Evaluate signal proof against the run's exact frozen specification."""
    executed = [by_ref.get(ref) for name, ref in run.references if name == "executes"]
    if len(executed) != 1 or (spec := executed[0]) is None or spec.values.get("specification_state") != "frozen":
        return None, "signal run must execute exactly one resolvable frozen specification"

    def entries(record: Record, field: str) -> list[list[str]]:
        return [token.split("|") for token in record.values.get(field, []) if token.partition("|")[0].strip().casefold() == "signal"]

    rules = entries(spec, "decision_gates")
    findings = entries(run, "gate_findings")
    if len(rules) != 1 or len(findings) != 1:
        return None, "expected exactly one signal rule on the executed spec and one signal finding on the run"
    rule, finding = rules[0], findings[0]
    if len(rule) < 3 or rule[:3] != finding[:3] or rule[0] != "signal" or re.fullmatch(r"[a-z][a-z0-9_-]*", rule[2]) is None:
        return None, "malformed or mismatched signal rule and finding header"

    def numbers(*tokens: str) -> tuple[Decimal, ...] | None:
        if any(re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", token) is None for token in tokens):
            return None
        return tuple(Decimal(token) for token in tokens)

    if rule[1] == "p_test" and len(rule) == len(finding) == 5:
        values = numbers(rule[3], finding[3])
        directions = {"positive", "negative"}
        if values is None or not (0 < values[0] < 1 and 0 <= values[1] <= 1) or rule[4] not in directions or finding[4] not in directions:
            return None, "invalid p-test alpha, p, or direction"
        alpha, p = values
        if p > alpha:
            return "null", ""
        return ("supportive" if rule[4] == finding[4] else "contradictory"), ""
    if rule[1] == "equivalence_ci" and len(rule) == len(finding) == 6:
        values = numbers(*rule[3:], *finding[3:])
        if values is None:
            return None, "invalid equivalence bounds, confidence level, or interval"
        lower, upper, level, low, high, observed_level = values
        if not (lower < upper and low < high and 0 < level == observed_level < 1):
            return None, "invalid or mismatched equivalence bounds, confidence level, or interval"
        return ("supportive" if lower < low and high < upper else "null"), ""
    return None, "unsupported or malformed signal rule and finding"


def _approval_signal_failure(anchor: Record, reviewed: set[str], by_ref: dict[str, Record]) -> str | None:
    """Resolve the signal's one reviewed run without searching the wider closure."""
    run = anchor
    if anchor.values.get("record_type") == "evidence_assessment":
        if anchor.values.get("assessment_state") != "assessed" or anchor.values.get("assessment_relation") != "supports":
            return "signal assessment must be assessed and supporting"
        refs = [ref for name, ref in anchor.references if name == "based_on" and identity_type(ref.partition("@")[0]) == "run_result"]
        if len(refs) != 1 or refs[0] not in reviewed or refs[0] not in by_ref:
            return "signal assessment must be based on exactly one exact reviewed run"
        run = by_ref[refs[0]]
    if run.values.get("execution_state") != "succeeded":
        return "signal run must have succeeded"
    outcome, reason = _signal_outcome(run, by_ref)
    if outcome is None:
        return reason
    if outcome != "supportive" or run.values.get("scientific_outcome") != "supportive":
        return f"signal requires a declared and rule-confirmed supportive outcome; rule implies {outcome}, run declares {run.values.get('scientific_outcome')}"
    return None


def _check_approval(record: Record, by_ref: dict[str, Record], problems: list[Diagnostic]) -> bool:
    """Check every approved/current decision, independent of hypothesis stage."""
    record_id = str(record.values.get("record_id", ""))
    def issue(field: str, message: str, cause: CaptureExclusion | ResolutionFailure | None = None) -> None:
        problems.append(Diagnostic(record.relative_path, record_id, field, message, cause))

    for field in ("approver", "approver_role", "rationale", "scope", "review_conditions", "decided_at"):
        if not record.values.get(field) or record.values[field] in SENTINELS:
            issue(field, "current approval requires a known value; human identity and authority are not authenticated")
    findings = record.values.get("gate_findings", [])
    reviewed = set(record.values.get("reviewed_revisions", []))
    gates = {"data", "signal", "robustness", "implementation", "monitoring"}
    observed: list[str] = []
    for token in findings:
        pieces = token.split("|")
        if len(pieces) != 3:
            issue("gate_findings", f"expected entire <gate>|passed|<revision-reference> token: {token!r}")
            continue
        gate, status, ref = pieces
        observed.append(gate)
        if gate not in gates or status != "passed" or REF_RE.fullmatch(ref) is None or identity_type(ref.partition("@")[0]) not in {"run_result", "evidence_assessment"}:
            issue("gate_findings", f"invalid gate name, status, or evidence reference: {token!r}")
        elif ref not in reviewed or ref not in by_ref:
            issue("gate_findings", f"gate anchor must resolve to an exact reviewed evidence revision: {ref}")
        elif gate == "signal" and (failure := _approval_signal_failure(by_ref[ref], reviewed, by_ref)) is not None:
            issue("gate_findings", failure)
    if len(findings) != 5 or set(observed) != gates or len(observed) != len(set(observed)):
        issue("gate_findings", "current approval requires exactly one token for each of data, signal, robustness, implementation, monitoring")
    hypothesis_refs = [ref for name, ref in record.references if name == "approves"]
    pending = {f"{record_id}@{record.revision_id}"}
    visited: set[str] = set()
    affected_paths: set[str] = {record.relative_path}
    while pending:
        reference = min(pending)
        pending.remove(reference)
        if reference in visited:
            continue
        visited.add(reference)
        item = by_ref.get(reference)
        if item is None:
            cause = ResolutionFailure.STALE if any(ref.partition("@")[0] == reference.partition("@")[0] for ref in by_ref) else ResolutionFailure.MISSING
            issue("reviewed_revisions", f"{cause}: current approval dependency does not resolve: {reference}", cause)
            continue
        affected_paths.add(item.relative_path)
        kind = str(item.values.get("record_type", ""))
        if (exclusion := capture_exclusion(item)) is not None:
            issue("reviewed_revisions", f"{exclusion}: ineligible current approval dependency: {reference}", exclusion)
        outgoing = {ref for _, ref in item.references} | set(item.values.get("reviewed_revisions", []))
        if not outgoing <= reviewed:
            issue("reviewed_revisions", f"approval omits transitive reviewed dependencies: {', '.join(sorted(outgoing - reviewed))}")
        pending.update(outgoing - visited)
        if kind in {"experiment_specification", "run_result"} and [ref for name, ref in item.references if name == "tests"] != hypothesis_refs:
            issue("reviewed_revisions", f"reviewed experiment and run must test the exact approved hypothesis: {reference}")
        required_state = {"experiment_specification": ("specification_state", "frozen"), "run_result": ("execution_state", "succeeded"), "evidence_assessment": ("assessment_state", "assessed"), "dataset": ("fitness", "fit")}.get(kind)
        if required_state and item.values.get(required_state[0]) != required_state[1]:
            problems.append(Diagnostic(item.relative_path, str(item.values.get("record_id", "")), required_state[0], f"current approval requires {required_state[1]} reviewed dependency"))
        if kind in {"dataset", "variable"} and any(value in {"unknown", "not_evaluated", "unavailable"} for field, value in item.values.items() if field != "availability_precision" and isinstance(value, str)):
            problems.append(Diagnostic(item.relative_path, str(item.values.get("record_id", "")), "unknowns", "unresolved data contract blocks the current approval data gate"))
    return not any(problem.path in affected_paths for problem in problems)


def main() -> int:
    """Run the validator CLI and emit a machine-readable report."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--paths", nargs="+", type=Path, default=(), help="Audit paths relative to cwd; only returned records are scoped, all safety checks remain global")
    parser.add_argument("--check-staged-allowlist", type=Path, help="Read-only exact comparison with NUL-delimited Git-index paths")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.check_staged_allowlist is not None:
        staged, allowed, diagnostics = check_staged_allowlist(args.root, args.check_staged_allowlist)
        result = {
            "schema_version": "1",
            "audit_root": args.root.as_posix(),
            "safety_scope": "staged_git_index",
            "staged_paths": staged,
            "allowlist_paths": allowed,
            "diagnostics": [asdict(item) for item in diagnostics],
            "valid": not diagnostics,
        }
    else:
        records, diagnostics = scan(args.root, args.strict, tuple(args.paths))
        result = {
            "schema_version": "1",
            "audit_root": args.root.as_posix(),
            "requested_paths": [path.as_posix() for path in args.paths],
            "safety_scope": "global",
            "records": [
                {"path": item.relative_path, "record_id": item.values.get("record_id"), "record_type": item.values.get("record_type"), "revision_id": item.revision_id}
                for item in records
            ],
            "diagnostics": [asdict(item) for item in diagnostics],
            "valid": not diagnostics,
        }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if not diagnostics else 1


if __name__ == "__main__":
    raise SystemExit(main())

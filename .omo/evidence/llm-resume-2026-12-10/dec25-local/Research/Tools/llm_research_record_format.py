"""Parser and schema constants for LLM research records."""
# allow: SIZE_OK -- The closed 13-type schema tables share this boundary module;
# the task permits only this parser helper, not a separate schema-data module.

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path, PureWindowsPath
from typing import Callable, Final

COMMON: Final = {
    "schema_version", "record_id", "record_type", "revision_id", "title",
    "status", "created_at", "updated_at", "curator", "origin", "access",
    "rights_basis", "scope", "limitations", "unknowns", "relations",
}
LISTS: Final = {"limitations", "unknowns", "relations", "reviewed_revisions"}
TYPE_LISTS: Final = {
    "assumptions", "exclusions", "inputs", "outputs", "steps", "failure_modes",
    "validation_checks", "authors", "access_limitations", "conditions",
    "qc_performed", "qc_findings", "missingness_biases", "invariants",
    "validation_results", "data_requirements", "stop_rules", "exposure_history",
    "decision_gates", "errors", "artifacts", "gate_findings",
}
TYPE_FIELDS: Final = {
    "concept": {"definition", "assumptions", "exclusions"},
    "method": {"objective", "inputs", "outputs", "assumptions", "steps", "applicability", "failure_modes", "validation_checks", "implementation_locator"},
    "source": {"authors", "source_kind", "original_locator", "publication_info"},
    "source_revision": {"original_version", "retrieved_at", "locator", "review_depth", "asset_reference", "access_limitations", "export_content"},
    "claim": {"statement", "population", "sample_scope", "conditions", "measurable_meaning", "claim_state"},
    "evidence_assessment": {"assessment_state", "assessment_relation", "assessor", "assessed_at", "locator", "review_depth", "evidence_grade", "rubric_version", "rationale", "recency", "novelty", "evidence_dependence"},
    "dataset": {"provider_product_query", "source_version", "retrieved_at", "universe_identifiers", "advertised_coverage", "acquired_coverage", "qc_performed", "qc_findings", "acquisition_state", "fitness", "fitness_use", "schema_keys", "revision_policy", "time_semantics", "missingness_biases", "availability_precision"},
    "variable": {"definition", "key_granularity", "units_currency", "valid_domain", "null_policy", "native_frequency", "reference_time", "event_time", "publication_time", "receipt_time", "processing_time", "decision_time", "timezone_calendar", "availability_cutoff", "revision_policy", "adjustment_policy"},
    "transformation": {"producer", "consumer", "formula_code_digest", "parameters", "environment", "key_order", "units", "time_cutoff_logic", "invariants", "validation_results", "failure_disposition"},
    "hypothesis": {"research_stage", "mechanism", "prediction", "universe", "decision_rule_time", "horizon", "target_estimand", "baseline", "falsifier", "data_requirements", "availability_constraints", "cost_capacity", "validation_design", "stop_rules"},
    "experiment_specification": {"specification_state", "estimand_universe", "baseline", "chronological_splits", "dependence_controls", "selection_controls", "exposure_history", "holdout_policy", "parameters", "costs", "uncertainty_method", "falsifier_equivalence", "decision_gates", "stopping_monitoring"},
    "run_result": {"run_subtype", "code_configuration", "environment", "started_at", "ended_at", "execution_state", "errors", "artifacts", "metrics_uncertainty", "benchmarks", "scientific_outcome", "exposure_history", "gate_findings", "reproducibility"},
    "approval": {"approver", "approver_role", "decision", "decided_at", "rationale", "reviewed_revisions", "gate_findings", "review_conditions", "approval_validity"},
}
LEGACY_FIELDS: Final = {"dataset": {"availability_precision"}, "source_revision": {"export_content"}}
RELATIONS: Final = {
    "cites": (None, {"source_revision"}),
    "version_of": ({"source_revision"}, {"source"}),
    "assesses": ({"evidence_assessment"}, {"claim"}),
    "based_on": ({"evidence_assessment"}, {"source_revision", "run_result"}),
    "reports": ({"source_revision", "run_result", "evidence_assessment"}, {"claim"}),
    "supports": ({"evidence_assessment"}, {"claim"}),
    "refutes": ({"evidence_assessment"}, {"claim"}),
    "limits": ({"evidence_assessment"}, {"claim", "dataset", "variable", "transformation", "hypothesis", "experiment_specification", "run_result"}),
    "derived_from": ({"concept", "method", "claim", "dataset", "variable", "transformation", "hypothesis", "experiment_specification", "run_result"}, {"concept", "method", "source_revision", "claim", "dataset", "variable", "transformation", "hypothesis", "experiment_specification", "run_result"}),
    "uses": ({"method", "transformation", "hypothesis", "experiment_specification", "run_result"}, {"concept", "method", "dataset", "variable", "transformation"}),
    "tests": ({"experiment_specification", "run_result"}, {"hypothesis"}),
    "executes": ({"run_result"}, {"experiment_specification"}),
    "produces": ({"transformation", "run_result"}, {"dataset", "variable", "claim"}),
    "approves": ({"approval"}, {"hypothesis"}),
    "supersedes": (None, None),
}
REF_RE: Final = re.compile(r"^([a-z][a-z0-9_]*-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})@sha256:([0-9a-f]{64})$")
UUID_RE: Final = re.compile(r"^[a-z][a-z0-9_]*-([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})$")
SENTINELS: Final = {"unknown", "not_applicable", "not_evaluated", "unavailable"}
ENUM_KEYS: Final = {
    "schema_version", "record_id", "record_type", "revision_id", "status",
    "created_at", "updated_at", "curator", "origin", "access", "title",
    "assessment_state", "assessment_relation", "claim_state", "review_depth",
    "acquisition_state", "fitness", "research_stage", "specification_state",
    "execution_state", "scientific_outcome", "decision", "approval_validity",
}


class CaptureExclusion(StrEnum):
    """Closed eligibility causes shared by approval diagnostics and packets."""

    ACCESS = "excluded_access"
    PRECISION = "excluded_availability_precision"
    UNPROVEN_COPY = "excluded_export_content"
    FORBIDDEN_COPY = "excluded_forbidden_copy"


class ResolutionFailure(StrEnum):
    MISSING = "missing_record"
    STALE = "stale_revision"


@dataclass(frozen=True, slots=True)
class Record:
    """Parsed metadata; consumers must account for accompanying diagnostics."""

    path: Path
    relative_path: str
    values: dict[str, str | list[str]]
    revision_id: str
    references: tuple[tuple[str, str], ...]
    content: str


@dataclass(frozen=True, slots=True)
class Diagnostic:
    """One repairable validation finding."""

    path: str
    record_id: str
    field: str
    message: str
    cause: CaptureExclusion | ResolutionFailure | None = None


FORBIDDEN_COPY_DIAGNOSTIC: Final = 'forbidden_copy contradicts access "shareable"'


def has_availability_timestamp(values: dict[str, str | list[str]]) -> bool:
    """Accept an explicitly declared single-instant availability clock only."""
    value = values.get("availability_precision")
    if not isinstance(value, str) or not value.startswith("timestamp|"):
        return False
    instant = value.removeprefix("timestamp|")
    if instant == values.get("retrieved_at") or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", instant):
        return False
    try:
        datetime.strptime(instant, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def capture_exclusion(record: Record) -> CaptureExclusion | None:
    """Return the reason this exact revision cannot be captured or approved."""
    values = record.values
    source_revision = values.get("record_type") == "source_revision"
    if source_revision and values.get("export_content") == "forbidden_copy":
        return CaptureExclusion.FORBIDDEN_COPY
    if values.get("access") not in ("shareable", "local_only") or values.get("rights_basis") in SENTINELS:
        return CaptureExclusion.ACCESS
    if source_revision and values.get("export_content") != "permitted":
        return CaptureExclusion.UNPROVEN_COPY
    if values.get("record_type") == "dataset" and not has_availability_timestamp(values):
        return CaptureExclusion.PRECISION
    return None


def identity_type(identifier: str) -> str | None:
    """Parse a canonical, type-prefixed RFC 4122 UUID4 identity."""
    match = UUID_RE.fullmatch(identifier)
    kind = identifier.partition("-")[0]
    if match is None or kind not in TYPE_FIELDS:
        return None
    value = uuid.UUID(match.group(1))
    return kind if value.version == 4 and value.variant == uuid.RFC_4122 else None


def safe_relative(value: str) -> bool:
    """Accept only unambiguous vault-relative POSIX locations."""
    return not PureWindowsPath(value).drive and "\\" not in value and not any(ord(char) <= 31 or ord(char) == 127 for char in value) and all(
        part not in {"", ".", ".."} for part in value.split("/")
    )


def revision_for(text: str) -> str:
    """Return the schema revision after omitting only its metadata line."""
    normalized = text.replace("\r\n", "\n")
    lines = normalized.split("\n")
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return ""
    end = lines.index("---", 1)
    own = [i for i in range(1, end) if lines[i].startswith("revision_id:")]
    if len(own) != 1:
        return ""
    field = re.fullmatch(r'revision_id: ("(?:[^"\\]|\\.)*")', lines[own[0]])
    if field is None:
        return ""
    try:
        digest = json.loads(field.group(1))
    except ValueError:
        return ""
    if re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None:
        return ""
    return "sha256:" + hashlib.sha256("\n".join(lines[:own[0]] + lines[own[0] + 1:]).encode("utf-8")).hexdigest()


def parse_record(path: Path, root: Path) -> tuple[Record | None, list[Diagnostic]]:
    """Parse and validate one record at the serialization boundary."""
    path, root = path.absolute(), root.absolute()
    if not path.is_relative_to(root) or not path.resolve().is_relative_to(root.resolve()):
        return None, [Diagnostic(str(path), "", "path", "record path escapes root")]
    relative = path.relative_to(root).as_posix()
    if not safe_relative(relative):
        return None, [Diagnostic(relative, "", "path", "unsafe vault-relative POSIX path")]
    try:
        raw = path.read_bytes()
        text = raw.decode("utf-8")
    except (UnicodeDecodeError, OSError) as error:
        return None, [Diagnostic(relative, "", "", f"cannot read strict UTF-8: {error}")]
    rid = ""
    problems: list[Diagnostic] = []

    def issue(field: str, message: str) -> None:
        problems.append(Diagnostic(relative, rid, field, message))

    if raw.startswith(b"\xef\xbb\xbf") or "\x00" in text or "\r" in text.replace("\r\n", ""):
        issue("frontmatter", "BOM, NUL, or lone CR is forbidden")
    text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    if not lines or lines[0] != "---":
        return None, [Diagnostic(relative, "", "frontmatter", "record must begin with --- at byte zero")]
    close = next((i for i in range(1, len(lines)) if lines[i] == "---"), -1)
    if close < 0:
        issue("frontmatter", "missing closing --- delimiter")
        return None, problems
    values: dict[str, str | list[str]] = {}
    line_numbers: dict[str, int] = {}
    for number, line in enumerate(lines[1:close], 2):
        item = line
        match = re.fullmatch(r"([a-z][a-z0-9_]*): (.+)", item)
        if match is None or "\t" in item:
            issue(f"line:{number}", "unsupported frontmatter syntax; expected key: JSON string or string list")
            continue
        key, raw_value = match.groups()
        if raw_value != raw_value.strip():
            issue(key, f"extra whitespace outside JSON value at line {number}")
            continue
        if key in line_numbers:
            issue(key, f"duplicate key at line {number}; first appears at line {line_numbers[key]}")
            continue
        line_numbers[key] = number
        try:
            decoded = json.loads(raw_value)
        except (ValueError, RecursionError) as error:
            issue(key, f"invalid JSON value at line {number}: {error}")
            continue
        if isinstance(decoded, str):
            parsed: str | list[str] = decoded
            strings = [decoded]
        elif isinstance(decoded, list) and all(isinstance(value, str) for value in decoded):
            parsed = decoded
            strings = decoded
            outside_strings = re.sub(r'"(?:[^"\\]|\\.)*"', '""', raw_value)
            if any(char != " " for char in re.findall(r"\s", outside_strings)):
                issue(key, "JSON arrays permit ASCII spaces only")
        else:
            issue(key, f"unsupported JSON value at line {number}; only strings and string lists are allowed")
            continue
        if any(not value or not value.strip() or any(ord(char) <= 31 or ord(char) == 127 or 0xD800 <= ord(char) <= 0xDFFF for char in value) for value in strings):
            issue(key, "strings must be nonempty, printable, and contain no unpaired surrogate")
        if isinstance(parsed, list) and len(set(parsed)) != len(parsed):
            issue(key, "list items must be unique")
        values[key] = parsed
    rid_value = values.get("record_id", "")
    rid = rid_value if isinstance(rid_value, str) else ""
    if problems:
        return None, [Diagnostic(relative, rid, item.field, item.message) for item in problems]
    record_type_value = values.get("record_type", "")
    record_type = record_type_value if isinstance(record_type_value, str) else ""
    allowed = COMMON | TYPE_FIELDS.get(record_type, set())
    for key in sorted(allowed - values.keys() - LEGACY_FIELDS.get(record_type, set())):
        issue(key, "required field is missing")
    for key in sorted(values.keys() - allowed):
        issue(key, "unknown or wrong-type field")
    for key, value in values.items():
        expected_list = key in LISTS | TYPE_LISTS
        if key in COMMON | set().union(*TYPE_FIELDS.values()) and expected_list != isinstance(value, list):
            issue(key, "wrong scalar/list shape")
    if any(item.message == "wrong scalar/list shape" for item in problems):
        return None, problems
    if values.get("schema_version") != "1":
        issue("schema_version", "only schema version 1 is supported")
    if record_type not in TYPE_FIELDS:
        issue("record_type", "unknown record type")
    if identity_type(rid) != record_type or record_type not in TYPE_FIELDS:
        issue("record_id", "must use the full record type and canonical RFC 4122 UUID4")
    if values.get("status") not in {"draft", "reviewed", "active", "retired", "superseded"}:
        issue("status", "invalid lifecycle status")
    if values.get("origin") not in {"user_input", "web_source", "model_inference", "record_synthesis"}:
        issue("origin", "invalid origin")
    for key in ("curator", "title"):
        if values.get(key) in SENTINELS:
            issue(key, "envelope identity text cannot be an unresolved-value sentinel")
    if values.get("access") not in {"shareable", "local_only", "restricted", "unknown"}:
        issue("access", "invalid access class")
    if values.get("access") == "unknown" and values.get("rights_basis") != "unknown":
        issue("rights_basis", 'access "unknown" requires rights_basis "unknown"')
    if "availability_precision" in values and values["availability_precision"] not in {"date_only", "unknown"} and not has_availability_timestamp(values):
        issue("availability_precision", "expected date_only, unknown, or timestamp|YYYY-MM-DDTHH:MM:SSZ with an independent availability instant")
    if "export_content" in values and values["export_content"] not in {"permitted", "forbidden_copy", "unknown"}:
        issue("export_content", "invalid enum value")
    if record_type == "source_revision" and values.get("export_content") == "forbidden_copy" and values.get("access") == "shareable":
        problems.append(Diagnostic(relative, rid, "export_content", FORBIDDEN_COPY_DIAGNOSTIC, CaptureExclusion.FORBIDDEN_COPY))
    if isinstance(values.get("created_at"), str) and isinstance(values.get("updated_at"), str) and values["created_at"] > values["updated_at"]:
        issue("updated_at", "must not precede created_at")
    for key in ("created_at", "updated_at", "retrieved_at", "assessed_at", "started_at", "ended_at", "decided_at"):
        value = values.get(key)
        if value in {"not_evaluated", "unavailable"}:
            issue(key, "timestamps permit only unknown or not_applicable sentinels")
        if isinstance(value, str) and (value not in SENTINELS or key in {"created_at", "updated_at"}):
            try:
                if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value) is None:
                    raise ValueError
                datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                issue(key, "expected real UTC timestamp YYYY-MM-DDTHH:MM:SSZ")
    for key in ("claim_state", "review_depth", "assessment_relation", "assessment_state", "acquisition_state", "fitness", "research_stage", "specification_state", "execution_state", "scientific_outcome", "decision", "approval_validity"):
        if key in values:
            enums = {
                "claim_state": {"proposed", "reported", "assessed"}, "review_depth": {"metadata", "abstract", "excerpt", "full_text"},
                "assessment_relation": {"reports", "supports", "refutes", "limits"}, "assessment_state": {"unassessed", "assessed", "needs_review"},
                "acquisition_state": {"not_started", "partial", "complete", "blocked", "excluded"}, "fitness": {"unknown", "not_evaluated", "fit", "unfit", "conditional"},
                "research_stage": {"proposed", "specified", "testing", "evaluated", "validated_edge", "stopped"},
                "specification_state": {"draft", "frozen", "retired"}, "execution_state": {"planned", "running", "succeeded", "failed", "cancelled"},
                "scientific_outcome": {"not_evaluated", "supportive", "null", "contradictory", "inconclusive"},
                "decision": {"approved", "rejected", "deferred"}, "approval_validity": {"current", "stale", "revoked"},
            }[key]
            if values[key] not in enums:
                issue(key, "invalid enum value")
    if "evidence_grade" in values and values["evidence_grade"] not in {str(number) for number in range(1, 11)} | {"unassessed"}:
        issue("evidence_grade", 'expected "1" through "10" or "unassessed"')
    if values.get("evidence_grade") == "unassessed" and values.get("assessment_state") == "assessed":
        issue("evidence_grade", "assessed records require a numeric grade")
    if values.get("assessment_state") == "assessed" and any(not values.get(key) or values[key] in SENTINELS for key in ("rubric_version", "rationale")):
        issue("assessment_state", "assessed records require a rubric, rationale, and numeric grade")
    if values.get("execution_state") in {"planned", "running"} and values.get("scientific_outcome") != "not_evaluated":
        issue("scientific_outcome", "an incomplete run cannot claim a completed scientific outcome")
    _check_unknown_reasons(values, record_type, issue)
    revision = revision_for(text)
    stored_revision = values.get("revision_id", "")
    if not isinstance(stored_revision, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", stored_revision):
        issue("revision_id", "expected sha256 followed by 64 lowercase hex digits")
    elif revision != stored_revision:
        issue("revision_id", f"content digest mismatch; computed {revision}")
    references: list[tuple[str, str]] = []
    relation_values = values.get("relations", [])
    if isinstance(relation_values, list):
        for token in relation_values:
            pieces = token.split("|")
            if len(pieces) != 2 or token.strip() != token:
                issue("relations", f"invalid relation token {token!r}")
                continue
            relation, reference = pieces
            if REF_RE.fullmatch(reference) is None or identity_type(reference.partition("@")[0]) is None or relation not in RELATIONS:
                issue("relations", f"invalid relation or revision reference {token!r}")
                continue
            references.append((relation, reference))
    reviewed = values.get("reviewed_revisions", [])
    if isinstance(reviewed, list):
        for reference in reviewed:
            if REF_RE.fullmatch(reference) is None or identity_type(reference.partition("@")[0]) is None:
                issue("reviewed_revisions", f"invalid revision reference {reference!r}")
    return Record(path, relative, values, revision, tuple(references), text), problems


def _check_unknown_reasons(
    values: dict[str, str | list[str]],
    record_type: str,
    issue: Callable[[str, str], None],
) -> None:
    """Require one exact reason for every reserved unresolved sentinel."""
    reasons = values.get("unknowns", [])
    parsed: dict[str, tuple[str, str]] = {}
    if isinstance(reasons, list):
        for entry in reasons:
            parts = entry.split("|", 2)
            if len(parts) != 3 or not parts[2].strip():
                issue("unknowns", "reason must be field|sentinel|nonempty reason")
                continue
            field, sentinel, reason = parts
            if field in parsed:
                issue("unknowns", f"multiple reasons for field {field}")
            parsed[field] = (sentinel, reason)
    candidates = {"rights_basis", "scope", "limitations"}
    candidates.update(TYPE_FIELDS.get(record_type, set()))
    candidates.update({"access", "fitness", "scientific_outcome", "evidence_grade"})
    candidates -= ENUM_KEYS
    candidates.update({"access", "fitness", "scientific_outcome", "evidence_grade"})
    unresolved: dict[str, str] = {}
    for field in candidates:
        value = values.get(field)
        if isinstance(value, str) and value in SENTINELS:
            unresolved[field] = value
        elif isinstance(value, list) and any(item in SENTINELS for item in value) and field not in {"relations", "reviewed_revisions"}:
            if len(value) != 1:
                issue(field, "a sentinel in a list must be its sole item")
            unresolved[field] = next(item for item in value if item in SENTINELS)
    if values.get("evidence_grade") == "unassessed":
        unresolved["evidence_grade"] = "unassessed"
    for field, sentinel in unresolved.items():
        if parsed.get(field, (None, ""))[0] != sentinel:
            issue(field, f"{sentinel} requires one matching unknowns reason")
    if values.get("evidence_grade") == "unassessed" and "evidence_grade" not in parsed:
        issue("evidence_grade", 'unassessed requires an "unknowns" reason')
    for field in parsed.keys() - unresolved.keys():
        issue("unknowns", f"orphan reason for {field}")


def path_key(relative_path: str) -> str:
    """Compute the schema's case-folded NFC collision key."""
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", relative_path).casefold())

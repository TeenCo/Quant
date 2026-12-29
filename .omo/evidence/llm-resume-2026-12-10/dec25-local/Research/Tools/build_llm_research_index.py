#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# How to run: python Research/Tools/build_llm_research_index.py --root Research
"""Deterministic local research views; authored Markdown remains authoritative."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TypeAlias, TypedDict

from llm_research_record_format import (
    REF_RE, RELATIONS, CaptureExclusion, Record, ResolutionFailure,
    capture_exclusion, identity_type, parse_record, safe_relative,
)
from validate_llm_research_library import scan

JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
JsonObject: TypeAlias = dict[str, JsonValue]


class Snapshot(TypedDict):
    record_id: str
    revision_id: str
    path_at_capture: str
    access_at_capture: str
    content: str


Reference = TypedDict("Reference", {"from": str, "relation": str, "to": str, "status": str})


class Packet(TypedDict):
    packet_id: str
    snapshots: list[Snapshot]
    roots: list[str]
    references: list[Reference]
    caveats: list[str]
    exclusions: list[str]


class BuildError(Exception):
    """A boundary failure; exception traceback state must remain mutable."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


def canonical(payload: Packet) -> bytes:
    """Encode the normative manifest without its self-identifying digest."""
    return json.dumps({key: value for key, value in payload.items() if key != "packet_id"},
                      ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def reference(record: Record) -> str:
    return f"{record.values['record_id']}@{record.revision_id}"


def archived_manifest(text: str) -> Packet:
    """Parse the complete archived envelope before trusting its content digest."""
    def unique_members(pairs: list[tuple[str, JsonValue]]) -> JsonObject:
        names = [key for key, _ in pairs]
        if len(names) != len(set(names)):
            raise BuildError("corrupt_packet: duplicate JSON object member")
        return dict(pairs)

    try:
        payload = json.loads(text, object_pairs_hook=unique_members)
    except (ValueError, RecursionError) as error:
        raise BuildError("corrupt_packet: invalid JSON") from error
    if not isinstance(payload, dict) or set(payload) != set(Packet.__annotations__) or not isinstance(payload["packet_id"], str):
        raise BuildError("corrupt_packet: invalid manifest shape")
    if any(not isinstance(payload[key], list) for key in ("roots", "caveats", "exclusions", "snapshots", "references")):
        raise BuildError("corrupt_packet: manifest collections must be lists")
    for key in ("roots", "caveats", "exclusions"):
        values = payload[key]
        if any(not isinstance(value, str) for value in values) or values != sorted(set(values)):
            raise BuildError(f"corrupt_packet: {key} must contain sorted unique strings")
    for key, fields in (("snapshots", Snapshot.__annotations__), ("references", Reference.__annotations__)):
        if any(not isinstance(value, dict) or set(value) != set(fields) or
               any(not isinstance(field, str) for field in value.values()) for value in payload[key]):
            raise BuildError(f"corrupt_packet: invalid {key} shape")
    refs = payload["roots"] + [value[field] for value in payload["references"] for field in ("from", "to")]
    if any(REF_RE.fullmatch(value) is None or identity_type(value.partition("@")[0]) is None for value in refs):
        raise BuildError("corrupt_packet: invalid exact revision reference")
    triples = [(value["from"], value["relation"], value["to"]) for value in payload["references"]]
    snapshots = [(value["record_id"], value["revision_id"]) for value in payload["snapshots"]]
    if triples != sorted(set(triples)) or snapshots != sorted(set(snapshots)):
        raise BuildError("corrupt_packet: snapshots and references must be sorted and unique")
    if any(value["relation"] not in {*RELATIONS, "reviewed_revisions"} or
           value["status"] not in {"resolved", "missing", "excluded"} for value in payload["references"]):
        raise BuildError("corrupt_packet: invalid relation or resolution status")
    if payload["packet_id"] != "sha256:" + hashlib.sha256(canonical(payload)).hexdigest():
        raise BuildError("corrupt_packet: invalid digest")
    return payload


def archives(out: Path) -> tuple[tuple[Record, Snapshot], ...]:
    """Verify historical bytes and structure, independently of capture eligibility."""
    found: dict[str, tuple[Record, Snapshot]] = {}
    for path in sorted((out / "packets").glob("*.json")):
        payload = archived_manifest(path.read_text(encoding="utf-8"))
        if path.stem != payload["packet_id"].removeprefix("sha256:"):
            raise BuildError("corrupt_packet: archive filename differs from digest")
        included: dict[str, Record] = {}
        for snapshot in payload["snapshots"]:
            if set(snapshot) != set(Snapshot.__annotations__) or not all(isinstance(value, str) for value in snapshot.values()) or not safe_relative(snapshot["path_at_capture"]) or "\r" in snapshot["content"]:
                raise BuildError("corrupt_snapshot: invalid shape or relative path")
            with TemporaryDirectory() as temporary:
                root = Path(temporary)
                file = root / "snapshot.md"
                file.write_text(snapshot["content"], encoding="utf-8", newline="\n")
                record, problems = parse_record(file, root)
            if record is None or any(problem.cause != CaptureExclusion.FORBIDDEN_COPY for problem in problems):
                raise BuildError("corrupt_snapshot: invalid record content")
            if (str(record.values["record_id"]), record.revision_id, str(record.values["access"])) != (snapshot["record_id"], snapshot["revision_id"], snapshot["access_at_capture"]):
                raise BuildError("corrupt_snapshot: metadata mismatch")
            record = Record(record.path, snapshot["path_at_capture"], record.values, record.revision_id, record.references, record.content)
            key = reference(record)
            included[key] = record
            if key in found and found[key][1]["content"] != snapshot["content"]:
                raise BuildError("corrupt_snapshot: unequal content for identical revision")
            found[key] = (record, snapshot)
        expected = {(key, relation, target) for key, record in included.items()
                    for relation, target in (*record.references, *(("reviewed_revisions", ref) for ref in record.values.get("reviewed_revisions", [])))}
        actual = {(value["from"], value["relation"], value["to"]) for value in payload["references"]}
        if not set(payload["roots"]) <= included.keys() or actual != expected:
            raise BuildError("corrupt_packet: unresolved root or inconsistent outgoing references")
        for value in payload["references"]:
            target = value["to"]
            domains, ranges = RELATIONS.get(value["relation"], (None, None))
            if domains is not None and identity_type(value["from"].partition("@")[0]) not in domains or ranges is not None and identity_type(target.partition("@")[0]) not in ranges:
                raise BuildError("corrupt_packet: incompatible relation types")
            resolved = value["status"] == "resolved"
            if resolved != (target in included):
                raise BuildError("corrupt_packet: reference status disagrees with snapshots")
            if not resolved:
                excluded = value["status"] == "excluded"
                causes = CaptureExclusion if excluded else ResolutionFailure
                def reports_cause(entry: str) -> bool:
                    return any(entry.endswith(f"{cause}: {target}") for cause in causes)
                if not any(reports_cause(entry) for entry in payload["caveats"]):
                    raise BuildError("corrupt_packet: unresolved reference lacks its cause")
                if excluded and not any(reports_cause(entry) for entry in payload["exclusions"]):
                    raise BuildError("corrupt_packet: excluded reference lacks exclusion")
    return tuple(found[key] for key in sorted(found))


def build(root: Path, out: Path, requested: str = "") -> Path:
    """Build an index or packet; requested is an exact ID or ID@revision."""
    records, problems = scan(root, strict=False)
    fatal = next((item for item in problems if item.cause is None), None)
    if fatal is not None:
        raise BuildError(f"invalid_record: {fatal.path}:{fatal.field}: {fatal.message}")
    current = {str(item.values["record_id"]): item for item in records}
    live = {reference(item): item for item in records}
    available = dict(live)
    captured: dict[str, Snapshot] = {}
    if requested:
        for item, snapshot in archives(out):
            ref = reference(item)
            if ref not in live:
                available[ref] = item
                captured[ref] = snapshot
    available_ids = {ref.partition("@")[0] for ref in available}
    live_exclusions = {identifier: cause for identifier, item in current.items()
                       if (cause := capture_exclusion(item)) is not None}
    blocked_hypotheses = {item.record_id for item in problems if item.field == "research_stage"}
    packet: Packet = {"packet_id": "", "snapshots": [], "roots": [], "references": [], "caveats": [], "exclusions": []}

    def resolve(ref: str) -> Record | CaptureExclusion | ResolutionFailure:
        identifier = ref.partition("@")[0]
        if identifier in live_exclusions:
            return live_exclusions[identifier]
        item = available.get(ref)
        if item is None:
            return ResolutionFailure.STALE if identifier in available_ids else ResolutionFailure.MISSING
        return capture_exclusion(item) or item

    selected: set[str] = set()
    pending: set[str] = set()
    if requested:
        identifier, separator, _ = requested.partition("@")
        if identity_type(identifier) is None:
            raise BuildError("invalid_record_id: expected exact type-prefixed UUIDv4")
        if separator and REF_RE.fullmatch(requested) is None:
            raise BuildError("invalid_revision: expected full sha256 digest")
        if not separator:
            if identifier not in current:
                raise BuildError(f"missing_record: {identifier}")
            requested = reference(current[identifier])
        pending.add(requested)
        packet["roots"] = [requested]
    else:
        for ref, item in live.items():
            if (cause := capture_exclusion(item)) is None:
                pending.add(ref)
            else:
                packet["exclusions"].append(f"{cause}: {ref}")
    strict = bool(requested and requested.partition("-")[0] in {"evidence_assessment", "approval"})
    while pending:
        ref = min(pending)
        pending.remove(ref)
        if ref in selected:
            continue
        item = resolve(ref)
        if not isinstance(item, Record):
            if ref in packet["roots"]:
                raise BuildError(f"{item}: {ref}")
            continue
        selected.add(ref)
        identifier = ref.partition("@")[0]
        snapshot = captured.get(ref)
        if snapshot is None:
            snapshot = Snapshot(record_id=identifier, revision_id=item.revision_id,
                                path_at_capture=item.relative_path, access_at_capture=str(item.values["access"]),
                                content=item.content)
        packet["snapshots"].append(snapshot)
        if ref not in live and (item.values["record_type"] == "approval" or item.values.get("research_stage") == "validated_edge"):
            packet["caveats"].append(f"{ref}:stale_view: historical-only snapshot; current validated_edge use blocked")
        if identifier in blocked_hypotheses:
            packet["caveats"].append(f"{ref}:stale_view: no eligible current approval; current validated_edge use blocked")
        for field in ("limitations", "unknowns"):
            packet["caveats"].extend(f"{ref}:{field}: {value}" for value in item.values[field])
        outgoing = set(item.references) | {("reviewed_revisions", ref) for ref in item.values.get("reviewed_revisions", [])}
        for relation, target in sorted(outgoing):
            dependency = resolve(target)
            if isinstance(dependency, Record):
                status = "resolved"
                pending.add(target)
                if target not in live:
                    packet["caveats"].append(f"{ref}:stale_view: {target}; current validated_edge use blocked")
            else:
                status = "excluded" if isinstance(dependency, CaptureExclusion) else "missing"
                message = f"{item.relative_path}:{relation}: {dependency}: {target}"
                packet["caveats"].append(message)
                if status == "excluded":
                    packet["exclusions"].append(message)
                if strict or dependency == ResolutionFailure.STALE:
                    raise BuildError(message)
            packet["references"].append({"from": ref, "relation": relation, "to": target, "status": status})
        # Include every permitted assessment of this exact revision, not just support.
        pending.update(reference(candidate) for candidate in records
                       if candidate.values["record_type"] == "evidence_assessment" and capture_exclusion(candidate) is None
                       and any(target == ref and relation in {"assesses", "supports", "refutes", "limits"}
                               for relation, target in candidate.references))
    packet["snapshots"].sort(key=lambda value: (value["record_id"], value["revision_id"]))
    packet["references"].sort(key=lambda value: (value["from"], value["relation"], value["to"]))
    packet["caveats"] = sorted(set(packet["caveats"]))
    packet["exclusions"] = sorted(set(packet["exclusions"]))
    packet["packet_id"] = "sha256:" + hashlib.sha256(canonical(packet)).hexdigest()
    data = json.dumps(packet, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    destination = out / "packets" / (packet["packet_id"].removeprefix("sha256:") + ".json") if requested else out / "index.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    if requested and destination.exists():
        if destination.read_text(encoding="utf-8") != data:
            raise BuildError("corrupt_packet: immutable destination differs")
    else:
        destination.write_text(data, encoding="utf-8", newline="\n")
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--record-id", default="")
    parser.add_argument("--revision", default="")
    args = parser.parse_args()
    if args.revision and not args.record_id:
        parser.error("--revision requires --record-id")
    if args.record_id and identity_type(args.record_id) is None:
        parser.error("--record-id requires an exact type-prefixed UUIDv4")
    requested = args.record_id + ("@" + args.revision if args.revision else "")
    try:
        build(args.root, args.out or args.root / "_generated" / "llm_research_library", requested)
    except (BuildError, OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False, sort_keys=True))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

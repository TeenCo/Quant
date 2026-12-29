"""Independent read-only inventory registration preflight. No patch replay."""
import hashlib
import json
from pathlib import Path
import sys

CANDIDATE = Path('C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation')
GUARD = Path('C:/Users/Dell/Desktop/quant/.omo/evidence/st_01a257eb/registration-guard.json')
TARGET = 'Research/Data/LLM research library inventory.csv'
PATCH_NAME = 'register-77.apply_patch'


def exact_file(path):
    actual = path.resolve(strict=True)
    if actual != path or not actual.is_file():
        raise ValueError(f'Not a regular file at the exact path: {path} -> {actual}')
    return actual


def identity(data):
    return hashlib.sha256(data).hexdigest(), len(data)


def classify(pair, expected):
    matches = [state for state, value in expected.items() if pair == value]
    if len(matches) > 1:
        raise ValueError('Guard states are ambiguous')
    return matches[0] if matches else 'other'


def match_patch(data, digest):
    return hashlib.sha256(data).hexdigest() == digest


def main():
    guard_path = exact_file(GUARD)
    guard = json.loads(guard_path.read_bytes())
    print(f'guard_path={guard_path.as_posix()}')
    if guard['target'] != TARGET or guard['patch']['file'] != PATCH_NAME:
        raise ValueError('Guard names a different target or patch source')

    inventory_path = exact_file(CANDIDATE / TARGET)
    inventory = inventory_path.read_bytes()
    digest, size = identity(inventory)
    expected = {key: (guard[key]['sha256'], guard[key]['bytes'])
                for key in ('preimage', 'postimage')}
    state = classify((digest, size), expected)
    print(f'inventory_path={inventory_path.as_posix()}')
    print(f'inventory_sha256={digest}\ninventory_bytes={size}')
    for key, (expected_digest, expected_size) in expected.items():
        print(f'{key}_expected_sha256={expected_digest} {key}_expected_bytes={expected_size}')
        print(f'{key}_sha_match={digest == expected_digest} {key}_length_match={size == expected_size}')
    print(f'inventory_state={state}')

    patch_path = exact_file(guard_path.parent / PATCH_NAME)
    if patch_path.is_relative_to(CANDIDATE):
        raise ValueError('Patch source is inside the candidate')
    patch = patch_path.read_bytes()
    patch_digest, patch_size = identity(patch)
    expected_patch_digest = guard['patch']['sha256']
    patch_match = match_patch(patch, expected_patch_digest)
    target_match = patch.splitlines()[:2] == [b'*** Begin Patch', f'*** Update File: {TARGET}'.encode()]
    print(f'patch_source={patch_path.as_posix()}')
    print('patch_source_state=regular file at guard-relative path, outside candidate')
    print(f'patch_sha256={patch_digest}\npatch_bytes={patch_size}')
    print(f'patch_expected_sha256={expected_patch_digest}\npatch_hash_match={patch_match}')
    print(f'patch_target_header_match={target_match}')

    changed_inventory = identity(bytes([inventory[0] ^ 1]) + inventory[1:])
    stale_ok = changed_inventory[1] == size and classify(changed_inventory, expected) == 'other'
    wrong_size_ok = classify((digest, size + 1), expected) == 'other'
    changed_patch = bytes([patch[0] ^ 1]) + patch[1:]
    patch_control_ok = len(changed_patch) == patch_size and not match_patch(changed_patch, expected_patch_digest)
    print(f'ADV-01 same_length_inventory_change_rejected={stale_ok}')
    print(f'ADV-02 correct_inventory_digest_wrong_length_rejected={wrong_size_ok}')
    print(f'ADV-03 same_length_patch_change_rejected={patch_control_ok}')

    if not all((patch_match, target_match, stale_ok, wrong_size_ok, patch_control_ok)) or state == 'other':
        print('preflight=FAIL')
        return 1
    if state == 'postimage':
        print('preflight=STOP_ALREADY_POSTIMAGE')
        return 2
    print('preflight=PASS_PREIMAGE')
    return 0


if __name__ == '__main__':
    try:
        result = main()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print(f'preflight=FAIL: {error}', file=sys.stderr)
        result = 1
    print(f'preflight_exit={result}')
    sys.exit(result)

"""Read and authenticate the exact acquisition review inputs on Linux."""

import hashlib
import os
import stat
import sys
from contextlib import ExitStack
from typing import Final

ROOT: Final = "/mnt/c/Users/Dell/Desktop/Quant"
PLAN: Final = ".omo/plans/lse-remaining-data-acquisition.md"
INPUTS: Final = (
    (PLAN, "f7eeea0deb89cc1ab33a6e3a4537ae5a4b761a3f8bfc0d18a5de15d4e872b64f"),
    ("Research/Tools/sync_lse_daily_and_series.py", "23ada3976e9d7adefbbf0604b26fc67f287a68147b9a724372e72f9b25d1dab9"),
    ("Research/Tools/Run LSE daily series sync.md", "99b3e0c35c7609eaa36375c386bc09315b6212a73dc660e32bedad982d12f7b4"),
    ("Research/Tools/lse_reference_export_queue.py", "cbcfee71c171c0e207d34294a6e3948109e7661b1c92aed3eda57652eabb468f"),
    ("Research/Tools/Plan and run LSE reference exports.md", "26ca9d52fc47012d552441935112907a5b200623f0a9bc0fc9ee6ffd8bbba6c6"),
    ("Research/Tools/lse_metadata_preflight.py", "a27821f5d32c3b07216a75255dde6bd59d37ee134769bfb5eee57682c7623074"),
    ("Research/Data/Exhaustive dataset inventory and transformation protocol.md", "7e3091e2b76e38d85ea28f2bec76dac9ef1211e7172b94b9f5bdb3d15350d40e"),
)


class IntakeError(Exception):
    """The review cannot bind to the pinned inputs."""


def read_pinned(root: int, relative: str, expected: str) -> bytes:
    """Read and hash one fixed input from its final no-follow descriptor."""
    with ExitStack() as stack:
        parts = relative.split("/")
        parent = root
        for segment in parts[:-1]:
            parent = os.open(segment, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            stack.callback(os.close, parent)
            if not stat.S_ISDIR(os.fstat(parent).st_mode):
                raise IntakeError(relative)
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise IntakeError(relative)
            data = stream.read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise IntakeError(relative)
        return data


def main() -> int:
    """Emit the plan only after all seven pins match."""
    if sys.platform != "linux" or os.getcwd() != ROOT or os.open not in os.supports_dir_fd:
        print("INCONCLUSIVE: wrong workspace or unsupported platform", file=sys.stderr)
        return 2
    try:
        with ExitStack() as stack:
            root = os.open(ROOT, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            stack.callback(os.close, root)
            if not stat.S_ISDIR(os.fstat(root).st_mode):
                raise IntakeError(ROOT)
            snapshots = [read_pinned(root, path, digest) for path, digest in INPUTS]
    except (OSError, IntakeError) as error:
        print(f"INCONCLUSIVE: {error}", file=sys.stderr)
        return 2
    print(f"LSE_INTAKE_OK {ROOT} {len(snapshots)}", flush=True)
    for path, digest in INPUTS:
        print(f"{digest}  {path}", flush=True)
    if sys.argv[1:] != ["--hash-only"]:
        sys.stdout.buffer.write(snapshots[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())

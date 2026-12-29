"""Read the pinned historical family archive. No simulation or current-input validation."""
import hashlib
import io
import json
from pathlib import Path
import zipfile

RUN = 'a8ba6ad9e8c01d6c3ea8e889487828e9c7ab31491fb16aa12bbb7677b46e480f'
EXPECTED = 'e824158c083ab6a4ad12311181ff38f4a023d6b4de985ed9b5912126025f2e18'
ROOT = Path('market_data/pre_seed_07')


def verified_payload():
    path = ROOT/'execution'/RUN
    if hashlib.sha256((ROOT/'run_v1'/'manifest.json').read_bytes()).hexdigest()!=RUN:
        raise ValueError('Historical manifest mismatch')
    marker = json.loads((path/'family.ok').read_bytes())
    payload = (path/'family').read_bytes()
    if (marker['name']!='family' or marker['sha']!=EXPECTED or marker['size']!=len(payload)
            or hashlib.sha256(payload).hexdigest()!=EXPECTED):
        raise ValueError('Historical family checksum mismatch')
    return payload


def load():
    import numpy as np
    with np.load(io.BytesIO(verified_payload()),allow_pickle=False) as archive:
        return {name:archive[name] for name in archive.files}


def snapshot():
    """Load every array of the pinned family in NPY form without importing NumPy."""
    with zipfile.ZipFile(io.BytesIO(verified_payload())) as archive:
        return {name:archive.read(name) for name in archive.namelist()}


if __name__=='__main__':
    data = snapshot()
    # This file digest binds the exact non-object, one-byte bool array layout.
    def flags(name):
        blob = data[name+'.npy']
        if blob[:8]!=b'\x93NUMPY\x01\x00':
            raise ValueError('Unknown format')
        return blob[10+int.from_bytes(blob[8:10],'little'):]
    print(json.dumps(dict(mode='cached v1 results, descriptive only',run=RUN,
                          arrays=len(data),trials=len(flags('veto')),
                          vetoed=flags('veto').count(1),favorable=flags('favorable').count(1))))

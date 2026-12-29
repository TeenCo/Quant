# CLI observations — st_01a26111

The native validator CLI exited 1 before edits, 1 after the first write (Engineering copy error only; both Sources diagnostics cleared), then 0 after restoring the original `output` wording. The baseline report matched the preserved Markets report byte-for-byte, SHA-256 `4e0ebfd1c4c698ceb90431f67f81a88b2ec31b81cb66931ba545d12052de9dda`. Final report SHA-256: `67c17a7127f3d2008b3d1520b067ad125f2963f04ea6badd4f14d141b6133984`. Both contain 254 records; diagnostics went from 3 to 0.

## Selected preflight and postflight output

`st_01a26111-run-check.py pre` exited 0 with `CHECK PASS pre`; `st_01a26111-run-check.py post` exited 0 with `CHECK PASS post`.

- Engineering historical pre/post raw SHA-256: `6ae04b2a75d97fbafac2f34689a26e102fc5d52f407910a6a06cce989c1a4925` / `e4fdbaeba68b9b3e5e5c18df067c2a1af37d94b1ff7c79502742e48bc3920464`, matching preserved preflight. The inherited live file differed from that projection only by `approved storage` -> `approved artifact stores`, addition of explicit run identity and parentage to the validation check with condensed code/environment wording (the steps still list configuration), `where terms permit` -> `where permitted`, and removal of the comma after `(bitwise or tolerance)`. The applied edit changed only the method's own revision field; its `uses` pin stayed at `sha256:593096789f184c40250f53d312831a9015a1ed7ab114ddd0fe3c499d8f0c3dfd`.
- Sources Wave 3 native parser accepted all four chain records. Raw note bytes match in both worktrees. Normalized SHA-256 `19e4518a32a6b308dc57f7fdc341fb450ab388caf9aa2828e0b5d7f842568e3e`, 2848 bytes, matches the stored locator. Reviewed sections: Bibliography, Assessment, Summary and use, Caveats, Loss-differential interpretation. Identity delta: backlink plus self hash only. Source revision delta: backlink plus exact `version_of` plus self hash only. The review remains local secondary-note excerpt review, not primary-source review. Grade 5 and `reports` remain unchanged.
- Global eligible Markdown exact-pin sweep found six incoming edges for the checked identities and no others. Method -> concept and source revision -> source identity stayed exact. Claim `cites` and assessment `based_on` now pin `sha256:d59aae9ff6afaebc360a01c5a047f1ac21a11d55c3a476a79ea89e539121f2df`. Assessment `assesses` and `reports` both pin the new claim `sha256:8f20aa705b0fc3b96a16844172fe81398cc98ca74f59c272d99973e5bab7b2b9`. No incoming exact pin to the method or assessment. Both Sources dependents now link back to the exact source-note path, as required by the preserved allocation audit.
- `PROJECTED STRICT NATIVE 254 records, no diagnostics`. Native in-memory controls with internally valid digest rejected the historical Engineering concept pin once; historical Sources revision pin once; historical claim revision for both assessment edges twice. The separate same-locator changed-prose control failed with `reviewed-note digest or byte count mismatch`.
- `FINAL strict CLI report verified: 254 records, zero diagnostics`. The same 254 paths and identities appeared before and after. The method report row used the computed revision in both reports; the stored method header was verified separately. Pre/post 418 unowned-file aggregate matched `1f27a3121cec2c288baf7fb265162f81c938ecce50a970e26a733e26f1eb7dd7` (eligible non-owned Markdown, top-level Python tools, and inventory CSV). CSV `d2b22f56fcfad9b2f32db44625e4dec99594b5c2b0ed7235d4997364fd9b6935`; Git index `87ed2612a6965664bb694720d64a210d273ce8695c1d900fba08d67d071e55a9`, empty staged diff; HEAD `54c665de834d17ef08a2bfafd5c1e65f18d7a154`. These values matched in both phases.

## Raw file SHA-256 (remediation worktree)

| Record or note | Before | Verified on-disk after |
|---|---|---|
| `method-03263739-58e7-42eb-add6-83af3543779b` | `81ac1be414eb1e46ed15c1ae11066405c63ec30d774fcf4d16acad7d7ab6306d` | `50c809dc023076c20ae350fc0548a22f1262c40aa3efe0eae12b62a7d5f4c0f9` |
| `claim-e718aae5-27a3-4cca-9e83-0eda8c925722` | `c3ce56ba964e972506fbd86f321f6db8e464466bd7e929f9dcd9d58e29da987b` | `7685915c42ebbe8f0148da9a8e628af07896282cdc69398f410f62d2e28a0831` |
| `evidence_assessment-578fca2a-5426-4949-a4e8-406c108512af` | `0aaddab43efea50767705c7b687e8e14baefb72582acef75c9bb85d2cb8f7837` | `ccbae2cbabd5ecb695423c893ee92566a709e6a9ae4d548018db3e7bbdaaf421` |
| `concept-2f493933-1078-42d7-963e-4741d51770bc` | `ce346ed2be8a5b04309f804e955fe736103f69cac5d56de6f48b0730e1b02b57` | same |
| `source-61c4cd58-1522-479c-920b-5dc6af4b521d` | `2a374cfd39e3275bf2ac978b13555cb1ecf9e40ceac9063e0037939a36943542` | same |
| `source_revision-7210465c-52ae-4268-b749-325e1b0cf970` | `28ff65277a9d4460e8d28bb3188cf192970af6060a6224ea58b496c54bed0bff` | same |
| `Sources/Diebold Mariano 1995.md` | `230c923869e1588ece6372424917d08461a36aa566ef6dae85e40e3394a3033f` | same |

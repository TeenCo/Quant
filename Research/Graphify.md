# Graphify

Graphify builds a local navigation index for this vault. It follows note headings and links and indexes Python helpers without running them. It does not infer relationships from prose or validate research claims.

## Build and query

From the repository root, with Graphify on `PATH` (verified with `graphifyy` 0.9.129):

```powershell
graphify update Research --force
graphify query "Data provenance and point-in-time" --graph Research/graphify-out/graph.json
```

Run the same update after editing notes or helpers. This uses the local Markdown quick scan and code extraction; no model API key is needed. Scope the command to `Research`, not the repository root: archived chats and private LSE outputs live outside the vault. `.graphifyignore` excludes Obsidian state, output, cache and common local credential files. Keep credentials and raw datasets outside the vault.

Open `Research/graphify-out/graph.html` for the visual graph or `Research/graphify-out/GRAPH_REPORT.md` for the report. Git ignores the generated directory.

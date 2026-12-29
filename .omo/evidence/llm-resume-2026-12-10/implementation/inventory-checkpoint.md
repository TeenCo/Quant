# Inventory root-folder checkpoint

Independent QA `st_01a261c6` reproduced two `folder` errors for canonical top-level `root` rows. The resume suite reproduced the same failure. `validate_llm_research_library.py` now expects `root` only when `Path(path).parent == Path(".")`; nested rows still require their exact POSIX parent. No CSV or authored record edits. The `path_key` import remains in place.

From the remediation candidate, `python -B Research/Tests/test_llm_research_library.py -v ResearchLibraryTests.test_inventory_allows_shared_reserved_merge_ids_before_materialization` completed with `Ran 1 test in 0.083s`, `OK`. The existing positive fixture was not edited.

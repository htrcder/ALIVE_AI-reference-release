# Goal2 Authority Order (SSOT)

SSOT documents:
1) Goal2_Full_Function_List_215_Merged.md (scope / full set)
2) Goal2_Spec_Locked.md (I/O locks, invariants, registrations)
3) Goal2_Execution_Semantics_Lock.md (run order, strategy switching, guards)
4) Goal2_Addendum_Completeness_Lock.md (completeness patches)

Navigation-only:
- 정리문서.md

Rules:
- Any conflict between SSOT documents MUST raise AMBIGUOUS_SPEC and stop.
- No “reasonable assumption”, no filling gaps by inference.
- Implementation MUST pass deterministic replay gates from Goal1.

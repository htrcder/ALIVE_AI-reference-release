from src.phase1.pruning import Candidate, prune_candidates

def test_pruning_tag_mismatch_and_density():
    required = 0x1234
    cands = [
        Candidate(node_id="A", tag16=required, density=0.2),
        Candidate(node_id="B", tag16=0x9999, density=0.9),  # tag mismatch drop
        Candidate(node_id="C", tag16=required, density=0.1), # low density drop
    ]
    out = prune_candidates(cands, required_tag16=required, density_threshold=0.15)
    assert [c.node_id for c in out] == ["A"]

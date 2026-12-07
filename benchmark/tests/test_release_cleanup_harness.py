"""Release cleanup (task release-cleanup M4, R:LIVE): dead harness code is gone, live code stays."""
import benchmark.interrupt as interrupt
import benchmark.judge as judge
import benchmark.score as score


def test_dead_harness_code_is_gone():
    for mod, name in ((score, "read_prior_wm_record"), (score, "authored_prose_paths"),
                      (score, "_workspace_artifacts"), (judge, "judge_fidelity"),
                      (judge, "judge_fidelity_median"), (judge, "build_rubric_prompt")):
        assert not hasattr(mod, name), f"{mod.__name__}.{name} is dead code and still ships"
    for mod, name in ((judge, "code_quality_annotation"), (judge, "build_code_quality_prompt"),
                      (judge, "build_judge_argv"), (score, "_BASH_WRITE"), (interrupt, "_BASH_WRITE"),
                      (score, "compute_ambiguity_detail"), (score, "transcript_prose")):
        assert hasattr(mod, name), f"{mod.__name__}.{name} is live and was removed"

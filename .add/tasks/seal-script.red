### refreeze: keeps — nine checks from the refuter; the task now has a .seal (on the freeze's code) · 2027-01-01T04:32:23Z
FFFFFFFFFFFFFFFFFFFFFFFFF.FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF........ [ 88%]
.........                                                                [100%]
=========================== short test summary info ============================
FAILED tests/test_seal_script.py::test_freeze_refuses_a_green_check - Asserti...
FAILED tests/test_seal_script.py::test_freeze_refuses_red_on_an_import_error
FAILED tests/test_seal_script.py::test_freeze_commits_stubs_sets_build_and_tags
FAILED tests/test_seal_script.py::test_a_check_edited_outside_a_refreeze_breaks_the_seal
FAILED tests/test_seal_script.py::test_build_and_evidence_do_not_break_the_seal
FAILED tests/test_seal_script.py::test_a_stronger_refreeze_is_listed - Assert...
FAILED tests/test_seal_script.py::test_a_loosening_refreeze_needs_a_human_name
FAILED tests/test_seal_script.py::test_a_refreeze_whose_checks_pass_before_the_build_is_refused
FAILED tests/test_seal_script.py::test_pass_and_risk_accepted_close_the_task
FAILED tests/test_seal_script.py::test_money_is_high_risk - AssertionError: a...
FAILED tests/test_seal_script.py::test_the_seal_survives_a_squash_merge - Ass...
FAILED tests/test_seal_script.py::test_audit_holds_high_risk_tasks_to_a_fresh_subagent_and_probes
FAILED tests/test_seal_script.py::test_audit_accepts_an_annotated_fresh_second_reader
FAILED tests/test_seal_script.py::test_high_risk_needs_one_fresh_subagent_at_either_beat[authorization-- second reader (self): ok\nrefuter (fresh subagent, security lens): 0 found-True]
FAILED tests/test_seal_script.py::test_high_risk_needs_one_fresh_subagent_at_either_beat[authorization-- second reader (self): ok\nlens: build=self \xb7 refute=general-purpose (fresh subagent): 0-True]
FAILED tests/test_seal_script.py::test_high_risk_needs_one_fresh_subagent_at_either_beat[data loss-- second reader (self): ok-False]
FAILED tests/test_seal_script.py::test_high_risk_needs_one_fresh_subagent_at_either_beat[authorization-- second reader (self): ok\nrefuter (no fresh subagent was used)-False]
FAILED tests/test_seal_script.py::test_high_risk_needs_one_fresh_subagent_at_either_beat[authorization-- second reader (self): ok, so a fresh subagent was skipped-False]
FAILED tests/test_seal_script.py::test_high_risk_needs_one_fresh_subagent_at_either_beat[data-- second reader (self): ok-True]
FAILED tests/test_seal_script.py::test_a_plain_floor_task_may_reread_itself
FAILED tests/test_seal_script.py::test_freeze_refuses_a_floor_task_without_a_second_reader[risks: []-risks: [authorization]-]
FAILED tests/test_seal_script.py::test_freeze_refuses_a_floor_task_without_a_second_reader[risks: []-risks: [data]-]
FAILED tests/test_seal_script.py::test_freeze_refuses_a_floor_task_without_a_second_reader[gives: []-gives: [S1 f() -> int]-]
FAILED tests/test_seal_script.py::test_freeze_refuses_a_floor_task_without_a_second_reader[gives: []-gives:\n  - S1 f() -> int-]
FAILED tests/test_seal_script.py::test_freeze_refuses_a_floor_task_without_a_second_reader[risks: []-risks: []----\nfloor_paths: [lib/*, calc*]  # core\n---\n]
FAILED tests/test_seal_script.py::test_comments_on_risks_and_gives_do_not_make_a_floor_task
FAILED tests/test_seal_script.py::test_a_later_task_may_change_a_verified_tasks_checks
FAILED tests/test_seal_script.py::test_a_check_edited_after_a_hard_stop_still_breaks_the_seal
FAILED tests/test_seal_script.py::test_a_bare_call_prints_usage_without_reading_the_script
FAILED tests/test_seal_script.py::test_audit_skips_legacy_tasks - AssertionEr...
FAILED tests/test_seal_script.py::test_dropping_a_check_id_needs_a_human_name
FAILED tests/test_seal_script.py::test_freeze_sets_build_even_with_a_comment_on_status
FAILED tests/test_seal_script.py::test_check_without_tags_still_honours_refreezes
FAILED tests/test_seal_script.py::test_freeze_refuses_a_missing_file_before_touching_anything
FAILED tests/test_seal_script.py::test_the_script_ships_in_all_three_trees - ...
FAILED tests/test_seal_script.py::test_the_release_gate_requires_the_script
FAILED tests/test_seal_script.py::test_the_skill_seals_and_checks_with_the_script
FAILED tests/test_seal_script.py::test_the_invariant_names_the_one_script - A...
FAILED tests/test_seal_script.py::test_ci_audits_with_the_base_branch_copy - ...
FAILED tests/test_seal_script.py::test_a_forged_seal_point_does_not_sign_a_weaker_check[full-list-refreeze(one): tidy]
FAILED tests/test_seal_script.py::test_a_forged_seal_point_does_not_sign_a_weaker_check[full-list-freeze(one): again]
FAILED tests/test_seal_script.py::test_a_forged_seal_point_does_not_sign_a_weaker_check[trimmed-list-refreeze(one): tidy]
FAILED tests/test_seal_script.py::test_a_forged_seal_point_does_not_sign_a_weaker_check[trimmed-list-freeze(one): again]
FAILED tests/test_seal_script.py::test_checks_gutted_after_verify_fail_the_audit_of_that_branch
FAILED tests/test_seal_script.py::test_a_later_seal_may_change_an_earlier_tasks_checks_in_one_branch
FAILED tests/test_seal_script.py::test_deleting_the_seal_or_the_task_fails_the_audit[.add/tasks/one.seal]
FAILED tests/test_seal_script.py::test_deleting_the_seal_or_the_task_fails_the_audit[.add/tasks/one.md]
FAILED tests/test_seal_script.py::test_a_change_to_a_sealed_check_alone_is_audited
FAILED tests/test_seal_script.py::test_a_hard_stop_fails_the_audit - Assertio...
FAILED tests/test_seal_script.py::test_done_without_a_verify_commit_fails_the_audit
FAILED tests/test_seal_script.py::test_a_block_list_of_risks_is_read - Assert...
FAILED tests/test_seal_script.py::test_a_command_that_ran_no_check_is_not_red[not-found]
FAILED tests/test_seal_script.py::test_a_command_that_ran_no_check_is_not_red[no-tests]
FAILED tests/test_seal_script.py::test_a_new_task_that_skipped_the_seal_fails_the_audit
FAILED tests/test_seal_script.py::test_an_explore_task_needs_no_seal_file - A...
FAILED tests/test_seal_script.py::test_a_hard_stop_written_as_a_bullet_still_fails
FAILED tests/test_seal_script.py::test_a_gutted_check_with_a_non_ascii_name_is_audited
FAILED tests/test_seal_script.py::test_a_moved_seal_tag_is_forged - Assertion...
FAILED tests/test_seal_script.py::test_a_check_the_base_branch_changed_and_merged_in_is_not_a_violation
FAILED tests/test_seal_script.py::test_a_commented_out_assertion_is_a_loosening
FAILED tests/test_seal_script.py::test_a_contract_only_change_can_be_refrozen
FAILED tests/test_seal_script.py::test_refreeze_seals_a_task_first_sealed_by_hand
FAILED tests/test_skill_only.py::test_the_method_is_one_skill_file_four_references_and_the_seal_script
63 failed, 18 passed in 9.42s
### exit 1

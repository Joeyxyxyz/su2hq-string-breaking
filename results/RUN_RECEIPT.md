# Run receipt (full, with the as-received runner's fake-backend rehearsal)

`./run.sh --with-asis-noise` started 2026-11-11T12:59:12Z at commit 2f37282b47f8f62ed1f2a5f2ffdf3ece191c6707 (code paths changed at start: 0), finished 2026-11-11T17:02:59Z.
Python 3.14.4 on Linux-7.0.0-38-generic-x86_64-with-glibc2.43; qiskit 2.6.1, qiskit-aer 0.18.2, qiskit-ibm-runtime 0.51.0.
Input zip sha256 8a8e5ba25df07500b9f90cebfd1c724132b46b63a03b1a91b798e7fc063d4fa4.

| check | result |
|---|---|
| asis_regenerated_bundle_byte_identical | `true` |
| asis_unitary_checks | `true` |
| asis_2q_depths | `[44, 76, 108, 140, 172, 344]` |
| asis_manifest_selftest | `true` |
| refined_bundle_identical_except_readme | `true` |
| refined_unitary_checks | `true` |
| refined_manifest_selftest | `true` |
| refined_synthetic_analysis_equals_asis | `true` |
| refined_runner_guards | `true` |
| refined_runner_guards_cases | `232` |
| qasm_replay_matches_reference | `true` |
| exact_model | `{"independent_trotter_vs_reference_max_abs": 4.981845064516016e-07, "meson_gap": 3.7449827167909397, "vacuum_fidelity_N12": {"A": 0.9566391195006547, "B": 0.9998551140892653}, "trotter_minus_exact_max_abs_t1to5": {"A": 0.1522558930140583, "B": 0.13305956350522552}, "energy_minima_N12": [[0.177525347` |
| scrambled_control_fraction_labelled_OK | `{"0.0": 1.0, "0.1": 0.99, "0.25": 1.0, "0.5": 0.96, "0.75": 0.76, "0.9": 0.4, "1.0": 0.2}` |
| paper_compare | `{"meson_gap_vs_fig13": -2.0906032460743518e-10, "classical_column_max_abs_diff": {"paper_protocol_theta_paperL6": 0.007044348855988147, "paper_protocol_armB": 0.007027521254978852, "paper_protocol_armA": 0.19913679794612882, "paper_protocol_theta_inf": 0.049030443350834174, "paper_protocol_theta_pap` |
| candidate_round1b | `{"replay_pass": true, "theta_pass": true, "theta": [0.1786877611, 0.1058949898], "reference_depth_pass": true, "vs_paper_classical": {"max_abs": 0.007043950139523025, "rms": 0.001946896432968136, "ml_shots_if_sampled": 13039.31568508974, "chi2_per_dof_at_8000_shots": 0.6132407845296768}, "depth_2q":` |
| candidate_round1b_fake_marrakesh | `{"1.0": {"raw_max_abs_dev": 0.2274, "odr_max_abs_dev": 0.0224, "odr_max_abs_z": 2.46, "paper_ibm_torino_max_abs_dev": 0.0137}, "2.0": {"raw_max_abs_dev": 0.3589, "odr_max_abs_dev": 0.0333, "odr_max_abs_z": 2.64, "paper_ibm_torino_max_abs_dev": 0.0281}, "3.0": {"raw_max_abs_dev": 0.4683, "odr_max_abs` |
| arm_a_origin | `{"arm_A_is_the_round1_frame_fit": true, "round1_frame_best": {"start": [0.18, 0.11], "theta": [0.1162982926284362, 0.2482760691287284], "rms": 0.01598279192714182}, "paper_frame_best": {"start": [0.15, 0.2], "theta": [0.17838803256607427, 0.10561830311891937], "rms": 0.0020191586986828304}}` |
| fake_marrakesh_rehearsal | `{"ring": [11, 12, 13, 14, 15, 19, 35, 34, 33, 32, 31, 18], "prereg_arm_pass_t_le_3": {"A": false, "B": false}, "raw_only": {"A": false, "B": false}, "rescaled_only": {"A": false, "B": false}, "by_time": {"A": {"t=1.0": "FAIL", "t=2.0": "FAIL", "t=3.0": "FAIL", "t=4.0": "REPORT", "t=5.0": "REPORT"}, ` |
| fake_marrakesh_asis_vs_refined | `{"passed": true, "counts": {"witness_counts.json": true, "physics_counts.json": true}}` |
| armN_zip_files | `42` |
| armN_asis_regenerated_bundle | `{"passed": true, "identical": 33, "n": 34, "numeric": {"reference_armN.json": 8.881784197001252e-16}}` |
| armN_refined_bundle_identical_except_readme | `{"passed": true, "identical": 32, "n": 34, "numeric": {"reference_armN.json": 8.881784197001252e-16}}` |
| armN_check | `{"passed": true, "qasm_replay": true, "structure": true, "model_vs_reference_max_abs": 4.981845065938489e-07, "table_is_continuous_time": true, "table_matches_circuits": false, "interior_t3": {"a000": {"table": 0.591, "continuous": 0.590525, "trotterized": 0.64213}, "a025": {"table": 0.45, "continuo` |
| armN_synthetic_rehearsal | `{"as_written": "PARTIAL/AMBIGUOUS", "monotone_t3": true, "monotone_t2": true, "alpha1_interior_z_from_0": 3.23, "alpha1_boundary_t3": 0.8026, "primary_test_1": {"t=2.0": false, "t=3.0": false}, "as_written_joint_errors": "PASS", "alpha1_interior_z_from_0_joint_errors": 2.57, "armN_py_rule_without_od` |
| armN_refined_analysis_equals_asis_armN_py | `{"passed": true, "numbers": 90, "max_abs_diff": 8.881784197001252e-16}` |
| armN_asis_verdict_depends_on_folder | `{"alone": "PARTIAL/INVESTIGATE", "with_round1_physics_counts": "PASS", "boundary_t3_alpha1": {"alone": 0.8025996784070244, "with_round1_physics_counts": 1.095246410528144}}` |
| armN_fake_marrakesh_rehearsal | `{"as_written": "PARTIAL/AMBIGUOUS", "monotone_t3": true, "monotone_t2": true, "alpha1_interior_z_from_0": 12.36, "alpha1_boundary_t3": 0.63519, "primary_test_1": {"t=2.0": false, "t=3.0": false}, "as_written_joint_errors": "PARTIAL/AMBIGUOUS", "alpha1_interior_z_from_0_joint_errors": 10.69, "armN_py` |
| round1b_check | `{"passed": true, "parts": {"pins": true, "preregistration": true, "odr_exact": true, "shots": true, "rule_edge_cases": true, "perfect_device": true}, "pins": 26, "witness_identical": 15, "circuits_sha256": "bbad6262f68d2521e7cc06f0020339f92b7201a882ed006efd776e48ff168e05", "prereg_status": "DRAFT", ` |
| round1b_synthetic_rehearsal | `{"verdict": "PASS", "status": "rehearsal: not a pre-registered verdict", "within_0p04": {"t=1.0": true, "t=2.0": true, "t=3.0": true}, "by_time": {"t=1.0": {"odr_max_abs_dev": 0.003856, "mirror_averaged_max_abs_dev": 0.002274, "odr_max_abs_z": 0.719167, "raw_max_abs_dev": 0.090626, "meson": {"exact"` |
| round1b_runner_equals_candidate_analysis_synthetic | `{"by_time": {"t=1.0": {"odr": 0.0, "raw": 0.0, "raw_err": 0.0, "keep_string": 0.0, "keep_vacuum": 0.0, "odr_err": 0.0, "meson_number_odr": 0.0, "max_abs_dev_sites_5to8": 0.0, "meson_number_raw": 0.0}, "t=2.0": {"odr": 0.0, "raw": 0.0, "raw_err": 0.0, "keep_string": 0.0, "keep_vacuum": 0.0, "odr_err"` |
| round1b_fake_marrakesh_rehearsal | `{"verdict": "FAIL", "status": "rehearsal: not a pre-registered verdict", "within_0p04": {"t=1.0": true, "t=2.0": true, "t=3.0": false}, "by_time": {"t=1.0": {"odr_max_abs_dev": 0.023438, "mirror_averaged_max_abs_dev": 0.015436, "odr_max_abs_z": 3.664045, "raw_max_abs_dev": 0.227803, "meson": {"exact` |
| round1b_runner_equals_candidate_analysis_fake_marrakesh | `{"same_counts": {"by_time": {"t=1.0": {"odr": 0.0, "raw": 0.0, "raw_err": 0.0, "keep_string": 0.0, "keep_vacuum": 0.0, "odr_err": 0.0, "meson_number_odr": 0.0, "max_abs_dev_sites_5to8": 0.0, "meson_number_raw": 0.0}, "t=2.0": {"odr": 0.0, "raw": 0.0, "raw_err": 0.0, "keep_string": 0.0, "keep_vacuum"` |

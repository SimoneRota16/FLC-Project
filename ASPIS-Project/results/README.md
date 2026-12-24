# Results

All the experiments were run with LLVM 21.1.8 on x86-64 Linux (a 4-core
virtual machine; gdb 15.1 and valgrind 3.22 for the fault injection), with
ASPIS `b66a090` ("master") and with the same commit plus the two patches of
`../aspis-integration/patches` ("fixed": the RASM fix and the test
entries).

## `compatibility/`

Logs of the official ASPIS harness (`pytest test.py -v` in `testing/`, one
line per build: `test.py::test_aspis[<test>-<cfc>-<data>] PASSED`), gzipped:

| File | ASPIS | Tests |
|---|---|---|
| `harness_master_first_version.log.gz` | master | the 48 tests of `tests.toml` and the first version of our 4 applications (commit `7074cd6` of this repository) |
| `harness_master.log.gz` | master | the 48 tests of `tests.toml` and our 4 applications |
| `harness_fixed.log.gz` | fixed (patches 0001-0002) | the same |

`../fault_injection/analyze.py --harness` turns them into the tables of
Section 3 of the report.

## `fault_injection/`

Written by `../fault_injection/campaign.py`:

- `metrics.csv`: one row per application and configuration: size of
  `.text`, comparisons inserted by EDDI in its checks (the "Comparison
  Counter" printed by `aspis.sh`), instructions executed in the program's own
  code in the golden run (counted by valgrind);
- `outcomes.csv`: one row per application, configuration and fault model:
  number of experiments per outcome, SDC rate with its 95% Wilson interval;
- `raw.csv.gz`: one row per experiment: `application`, `config`, `model`,
  `id`, `address` of the target instruction (as printed by `objdump`),
  `occurrence` (the fault is injected before its *k*-th execution), `target`
  register (`-` for an inverted branch), `bit` (-1 for an inverted branch),
  `outcome`, `exit` status (-1 if killed by a signal), `signal`, `time_ms`
  (duration of the experiment with gdb);
- `before_fix/`: the same files for EDDI+RASM compiled with ASPIS without
  patch 0001 (the RASM bug of the report);
- `repeat/`: the same files (`before_fix/` included) for a second run of
  everything on a new virtual machine, after installing LLVM and ASPIS again.
  The report uses it only to say how repeatable the results are (Appendix A);
- `fix_eddi/`: 1000 inverted branches in EDDI+RASM compiled with the branch
  `fix-eddi` of ASPIS (`8c33a30`), without and with patch 0001 (Section 6).

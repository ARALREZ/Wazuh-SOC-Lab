# Project 01 documentation update

This ZIP is a **documentation overlay** for the existing `01-ssh-brute-force` directory. It intentionally does not include or replace screenshots, Wazuh rule files, configuration fragments, test fixtures or scripts.

## Files included

- `01-ssh-brute-force/README.md`
- `01-ssh-brute-force/architecture/architecture.md`
- `01-ssh-brute-force/architecture/detection-flow.md`
- `01-ssh-brute-force/evidence/README.md`
- `01-ssh-brute-force/reports/test-results.md`
- `01-ssh-brute-force/tests/regression/expected-results.md`

## Apply

Extract this archive into the root of your local `Wazuh-SOC-Lab` checkout and allow it to overwrite the six matching Markdown files. The directory layout inside the ZIP is already repository-relative.

The archive does not modify `evidence/*.png`, scripts, test fixtures, XML rules, XML configuration fragments or `.gitignore`.

## Main corrections

- Removed the contradictory `DONE` / `IN PROGRESS` status and kept the project `IN PROGRESS` until the current regression suites and evidence review are complete.
- Corrected the description of rule `100005`: it uses `authentication_success` / `authentication_failed` group correlation, not a direct dependency on rule `100001`.
- Documented the observed fifth-attempt behavior for `100002` as specific to the tested Wazuh rule tree.
- Documented that `--include-slow` executes 17 fast cases again plus 6 delayed cases (23 total); it is not a slow-only option.
- Aligned the report and evidence register with the existing screenshots and the missing regression summary image.
- Kept historical, operator-reported and pending results explicitly distinguished. No new test execution is claimed.

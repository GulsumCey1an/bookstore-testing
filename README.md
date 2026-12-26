# Online Bookstore testing project
Read the separate student project brief for the authoritative requirements and weekly tasks. Run commands from this directory using Python 3.12.

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing

The supplied tests are only a starting point. Preserve the original implementation in Git before making changes. Do not treat the implementation as the specification.

## Running the final work
Run from this directory. The mutation and flaky scripts use temporary copies or separate demo files, so they do not change the application.

    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
    python tools/run_mutations.py rerun
    python tools/run_flaky_demo.py

- `tests/`: starter tests plus the expanded suite (`test_pricing.py`, `test_orders.py`)
- `flaky_demo/`: order-dependent test before and after its repair; not part of the final suite (`pytest.ini` limits collection to `tests/`)
- `evidence/`: terminal outputs, coverage reports, mutation tables and logs
- Git tags: `baseline` (original code), `tests-before-fixes` (3 failing tests), `corrected-v1` (all defects fixed)

To repeat mutation round 1, use the `corrected-v1` tests (67 tests) with `tools/run_mutations.py` from the final version. The result is saved as `evidence/mutation_LABEL.csv`.

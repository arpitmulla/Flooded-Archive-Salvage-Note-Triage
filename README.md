# Flooded Archive Salvage Note Triage

Complete Eris-style challenge package for an NLP archive-disaster salvage triage task.

- `raw/generate_raw.py` creates deterministic salvage notes and `raw/data.csv`.
- `dataset_description_eris_upload.md` is the dataset description for Eris.
- `prepare.py` creates public/private case-level splits and opaque IDs.
- `problem.md` is the solver-facing challenge statement.
- `grade.py` validates submissions and computes multiple-choice accuracy.
- `rubrics.yaml` contains task-specific rubric criteria.
- `solution.py`, `solution.ipynb`, and `reference_solution.py` provide a lightweight bag-of-words solvability baseline.

## Submission Mapping

Dataset upload:
- Title: `Flooded Archive Salvage Note Triage Dataset`
- Description: paste `dataset_description_eris_upload.md`
- Data files: upload a zip containing top-level `data.csv` and `generate_raw.py`
- License: `CC0 1.0 Public Domain`
- Source URL: use the GitHub repository URL once uploaded, or note deterministic synthetic local generation if the field accepts text.

Challenge:
- Domain: `NLP`
- Difficulty: `Medium`
- GPU: `A10G`
- Title: `Flooded Archive Salvage Note Triage`
- Grade direction: `Maximize`
- Min score: `0`
- Max score: `1`
- Tags: `text`, `classification`, `feature-engineering`, `small-data`
- Problem description: paste `problem.md`
- Grading script: paste `grade.py`
- Prepare script: paste `prepare.py`
- Rubrics: use `rubrics.yaml`
- Reference solution: upload `solution.ipynb` or `solution.py`

Reviewer-facing notes:
- This is preservation salvage-note triage, not ordinary sentiment/topic classification.
- Train/test splitting is case-level to avoid repeated-note leakage.
- The generator creates realistic operational noise, comparison-box decoys, and decision-table inference.
- The sample submission scores above zero and the lightweight reference baseline scores above random guessing.
- The raw upload includes `generate_raw.py`, making the synthetic source auditable.

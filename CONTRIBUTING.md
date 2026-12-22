# Contributing to EgoGuard-AR

EgoGuard-AR is a two-person semester project, but fixes, improvements and reproductions are welcome. This page
explains the workflow and the rules. The short version: work on a branch, re-execute what you change, never
commit dataset files, and keep the documentation in sync with the results.

Read first: [README](README.md) · [agent.md](agent.md) (rules for contributors and coding agents) ·
[docs/SETUP.md](docs/SETUP.md) (installation).

## 1 · Workflow

1. **Branch from `main`.** Use a prefix that says what the change is: `feat/…`, `fix/…`, `docs/…`, `exp/…`.
2. **Make the change.** Shared code goes into `Codes/notebooks/01_common_toolkit.ipynb`; the other notebooks
   only use it.
3. **Re-execute every notebook you changed**, top to bottom, so that the saved outputs match the code:
   `jupyter nbconvert --to notebook --execute --inplace <notebook>.ipynb --ExecutePreprocessor.timeout=-1
   --ExecutePreprocessor.kernel_name=egoguard`. If the change affects extraction (notebook 03), selection (04)
   or the toolkit (01), re-run the chain 03 → 04 → 05 → 07 as well.
4. **Update the documentation** that depends on your change: `docs/ARCHITECTURE.md` for behaviour,
   `docs/RESULTS.md` and the README for numbers, `plan.md` for status.
5. **Open a pull request.** Describe what changed and why, list the notebooks you re-executed, and paste the new
   `outputs/findings.txt` if results changed.

Commit messages: a short summary line in the imperative ("Add streaming selector"), followed by details if needed.

## 2 · Conventions

### Code

- Python 3.10 or newer (3.13 is what we test with); packages go into `Codes/requirements.txt`.
- 4-space indentation, compact NumPy and pandas, f-strings, lines up to about 130 characters.
- Small functions with a one-line docstring that names the concept implemented
  (`"""RANSAC homography: camera (ego) motion from dense optical flow."""`).
- Comments explain *why*. Keep the plain-language explanations: they are part of the project.
- No network calls to cloud services and no API keys; everything runs locally.

### Notebooks

- Run from `Codes/notebooks/`. Notebook 01 is loaded with `%run ./01_common_toolkit.ipynb` and never run by hand.
- A markdown cell before each code cell, written for a reader who is learning the concepts.
- Results are written to `outputs/` with `OUT / "table_….csv"` and figures with `plt.savefig(OUT / "….png")`.
- Derive numbers for prose from variables, not by typing them (see the "what we found" cell in notebook 05).
- Fix random seeds (`np.random.default_rng(…)`, `random_state=…`).

### Results and documentation

- Every number in the README or `docs/` must come from a committed file in `outputs/`, and the file is named
  next to it.
- Never edit a result file by hand; re-run the notebook that writes it.
- Keep the train / validation / test split by person. Report the test split once per frozen method.
- When results change, update `docs/RESULTS.md`, the results section of the README and the status in `plan.md`.
- Documentation style: British spelling, short sentences, tables for numbers, Mermaid for diagrams, relative
  links.

## 3 · Data rules (not negotiable)

- **Never commit or share** `Dataset/`, `Codes/cache/features/`, `Codes/models/`, `Codes/data/own/*`, virtual
  environments or backups. Charades-Ego is licensed for non-commercial academic use and **may not be
  redistributed**; the per-frame features are derived from it.
- **Record responsibly:** only people who agreed to be filmed; fake documents and dummy screens for privacy tests;
  show only masked frames in demos and screenshots.
- If you add a dataset, document its licence in `docs/SETUP.md` before anything is downloaded.

## 4 · Pull-request checklist

- [ ] The branch is up to date with `main` and contains only intended changes
- [ ] `git status` shows no dataset, feature, model or recording files
- [ ] Every changed notebook was re-executed and its saved outputs are up to date
- [ ] Numbers in the documentation match the files in `outputs/`
- [ ] `docs/` and `plan.md` were updated where behaviour, results or status changed
- [ ] The pull request says which notebooks were run and what changed in the results

## 5 · Reporting a problem

Open an issue with: what you ran (notebook and cell), what you expected, what happened (paste the error), and
your setup (operating system, Python version, CPU or GPU, `EGO_DATA_MODE`). Do not attach dataset videos or
unmasked frames.

## 6 · Working with AI assistants

AI tools are welcome, and [agent.md](agent.md) is written for them. The human who commits a change owns it: read
every line, run it, and be able to explain it. Treat any generated number as unverified until the notebook that
produces it has been re-executed.

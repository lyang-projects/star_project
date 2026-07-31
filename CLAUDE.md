# Star Project — Working Rules

This file is the standing rulebook for any Claude Code session working in this
repository. The user is new to Python and is building this project to learn as
they go — prioritize clarity and idiomatic Python over cleverness.

## Environment
- Language: Python. Testing framework: `unittest` (not pytest, nose, etc.).
- Only use libraries the user has explicitly approved in "Python Libraries."
  Do not add a new dependency (including stdlib-adjacent packaging like
  `requirements.txt` entries) without asking first.
- Do not install anything, change security settings, or touch anything outside
  this repository without explicit permission.

### Python Libraries (approved)
- `astropy` — computes real planet positions (`astropy.coordinates.get_body_barycentric`
  with the builtin ephemeris) and handles unit-safe conversions via
  `astropy.units`.
- `plotly` — renders the interactive 3D map (`star_map.py`). Opens in a
  browser tab via `figure.show()`.
- Standard library only otherwise (`dataclasses`, `math`, `base64`, `logging`)
  — no `pandas`/`Pillow`/etc. unless separately approved, to keep the
  dependency surface small.

### Galaxy backdrop
- `galaxy_background.py` generates the nebula backdrop as plain SVG text (an
  SVG noise filter + color lookup tables), base64-encoded and shown via
  Plotly's `layout.images` as a page-level background image.
- This is a genuinely fixed background (doesn't rotate with the 3D scene) —
  a `go.Surface` trace was tried first but lives inside the 3D scene's
  coordinate space, so it rotated along with everything else regardless of
  its shape (sphere or flat). Only a page-level image stays put.

### Solar system data
- Source: Astropy's builtin low-precision ephemeris, computed at runtime for
  the Sun + 8 planets (`planet_data.py`) — no static data file, no internet
  needed. Accuracy is roughly arcminute-level, which is plenty for a visual
  map; swap to the JPL DE440 ephemeris (via the `jplephem` package) if higher
  precision is ever needed.
- Positions are heliocentric (Sun-centered, in AU): computed by subtracting
  the Sun's barycentric position from each planet's, since Astropy's raw
  output is relative to the solar system barycenter, not the Sun itself.
- The previous star-field version (HYG database, 50 ly radius) was removed
  when the project pivoted to a solar system view. It was never committed to
  git, so it is not recoverable — rebuilding it means re-downloading and
  re-filtering the HYG database from scratch (see prior conversation, or ask
  the user).

## Running this project
- Dependencies live in a project-local venv at `.venv/` (gitignored), not the
  global Python install — a global `pip install` for this project previously
  forced a numpy upgrade that broke numpy<2.0 pins for unrelated packages
  (langchain, matplotlib, scikit-learn, scipy) already on the machine.
- Install/update deps: `.venv\Scripts\python.exe -m pip install -r requirements.txt`
- Run the map: `.venv\Scripts\python.exe star_map.py`
- Run tests: `.venv\Scripts\python.exe -m unittest discover -v`

## Before writing code
- List every file you plan to create or modify, up front, before making changes.
- If that list exceeds 3 files, stop and confirm the plan with the user before
  proceeding — do not just proceed with a large change.
- Check whether existing code can be reused or extended to solve the new
  problem before adding something new. Avoid redundancy.

## Code style
- Follow PEP 8. Variables and functions use `snake_case` (e.g. `log_directory`,
  `get_logger`), not camelCase — this was an explicit decision to keep the
  codebase idiomatic Python, overriding an earlier camelCase request.
- No magic numbers or unexplained literals. Give them a named constant
  (e.g. `MAX_LOG_FILE_BYTES = 1_000_000`, not a bare `1_000_000` inline).
- Encapsulate class members as private (`_name`) or protected according to
  what the design actually calls for — don't expose internals that callers
  don't need.

## Function design
- Single responsibility per function. If a function is doing two things,
  split it.
- Skip comments that just restate the code. Only comment where the *why* is
  non-obvious: a workaround, a tricky edge case, a constraint that isn't
  visible from the code itself.
- Reusable logic gets its own file/module rather than being copy-pasted or
  buried inside a larger function.

## Complexity
- Avoid deep nesting and compound/complex conditionals — prefer early returns
  or small helper functions over nested if/else chains.
- Avoid data structures that carry more shape/complexity than the problem
  needs (e.g. don't reach for a nested dict-of-dicts when a small class or
  named tuple is clearer).
- Keep concerns separated: logging, business logic, and I/O shouldn't be
  tangled in the same function.

## Errors and logging
- No silent failures or silent `return None`-on-error patterns — always log
  or raise so a failure is visible.
- Use `get_logger()` from `logger.py` for all logging rather than ad hoc
  `print()` or new `logging` setup in each module.
- All log output goes to the `logs/` folder (see `logger.py`). When you make
  changes that produce log output — especially errors — surface the relevant
  log lines back to the user in your response, don't just leave them in the
  file.

## Testing
- Every new function or module gets a corresponding `unittest` test in
  `tests/`, written or updated in the same change.
- Before declaring a task finished, run the tests and confirm they pass
  against the actual success criteria for that task — don't just assert
  success.

## When fixes aren't working
- If three consecutive attempts to fix the same issue fail, stop. Revert the
  failed attempts and re-evaluate the approach with the user rather than
  trying a fourth variation.

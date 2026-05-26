# badge_maker

Generates a printable PDF of employee badges from a CSV. Each badge shows a
name, the label "Job Link", and a Code 128 barcode of the employee number.
Cells are sized (3.4" × 2.15") to drop straight into a standard horizontal
ID-badge holder after trimming along the faint border.

## Setup (once)

Run from the `badge_maker` folder:

```powershell
python3 -m venv .venv
.\.venv\Scripts\Activate.ps1      # PowerShell
# .\.venv\Scripts\activate.bat    # cmd.exe
# source .venv/bin/activate       # bash / WSL
pip install -r requirements.txt
```

If PowerShell blocks the activate script, run once per user:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Usage

```powershell
# activate the venv first if you closed your shell
.\.venv\Scripts\Activate.ps1

python badge_maker.py employees.csv                 # writes badges.pdf
python badge_maker.py employees.csv -o spring.pdf   # custom output name
```

Open the resulting PDF and print at **100% / Actual Size** (not "Fit to
page") so the cells stay at the right dimensions. Cut along the faint
border, drop the insert into the holder.

## CSV format

Two columns: name, number. A header row is optional — it's auto-detected
and skipped if present.

```csv
name,number
Hilma Culp,10042
John Smith,12345
Jane Doe,67890
```

A working sample is in `sample.csv`.

## Customizing

All knobs are constants near the top of `badge_maker.py`:

| Constant            | What it does                                     |
| ------------------- | ------------------------------------------------ |
| `BADGE_W`, `BADGE_H`| Size of each badge cell (default CR80-ish)       |
| `COLS`, `ROWS`      | Grid layout per page (default 2 × 4 = 8/page)    |
| `LABEL`             | Middle line text — change to `"JobLink"` etc.    |

The barcode is Code 128 (handles digits + letters). To change symbology,
swap `code128.Code128(...)` in `draw_badge` for another class from
`reportlab.graphics.barcode` (e.g. `code39.Standard39`).

## Files

```
badge_maker.py     # the script
requirements.txt   # reportlab
sample.csv         # example input
badges.pdf         # generated output (gitignored if you add a .gitignore)
```

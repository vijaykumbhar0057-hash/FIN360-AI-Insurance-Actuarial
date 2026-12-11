# Windows setup — Module 9

1. Close FIN360 AI launcher, Excel and Power BI Desktop normally.
2. Save `FIN360_Module9_Final_Complete_Project.zip` in Downloads. For FIRST installation only, run in Windows CMD:

```bat
python -m zipfile -e "%USERPROFILE%\Downloads\FIN360_Module9_Final_Complete_Project.zip" "C:\FIN360_AI" && call "C:\FIN360_AI\FIN360_Module9_Final\START_FIN360_M9.bat"
```

If the ZIP is missing, use `dir "%USERPROFILE%\Downloads\*Module9*"` and use its exact filename. Before re-extracting over an existing Module 9 folder, back up your local edits. For repeat execution without re-extracting, close applications and run `call "C:\FIN360_AI\FIN360_Module9_Final\START_FIN360_M9.bat"`. The installer rebuilds the Module 9 generated CSVs, database and offline dashboard. It does not replace an existing nonempty native Power BI directory or portfolio, does not alter other modules or Git remotes, and refuses changed default input hashes. The launcher configuration is backed up before addition; a different existing Module 9 entry is retained. Restore only the specific configuration backup after checking changes made since installation; do not overwrite later module entries blindly.

Expected: 44 checks, 22 tables; 37 tests OK; 15 SQL reports; 25 workbook sheets and 292 cached formula comparisons; 12 PBIP pages / 49 visuals / 22 tables / 43 measures on first creation. If a directory is already present, it may be retained with a SKIP message; confirm manually. If SQLite is locked, close any database readers, then repeat the install. Do not delete unrelated files.

## Power BI manual step
On a successful first installation the script attempts to open the generated PBIP. If not, run:
```bat
start "" "C:\FIN360_AI\FIN360_PowerBI_Module9\FIN360_Module9_Insurance_Actuarial.pbip"
```
Click Home > Refresh, inspect all 12 pages, save as PBIX at `C:\FIN360_AI\FIN360_Module9_Final\FIN360_Module9_Insurance_Actuarial.pbix`. Export to PDF `FIN360_Module9_Insurance_Actuarial.pdf` and share it in chat for actual screenshot publication. Do not publish fake dashboard screenshots. Native rendering, Power Query refresh and file associations require local verification.

## Launcher / offline dashboard
Existing desktop shortcut should display Module 9 after restart. Click its dashboard, Excel, Power BI and guide shortcuts. If no modern launcher is installed, open the dashboard using `OPEN_DASHBOARD.bat` in the module folder. If an existing custom entry was retained, compare paths with `install.ENTRY` before making any change. No new server or port is required.

## GitHub
Local source portfolio: `C:\FIN360_AI\GitHub_Portfolio\FIN360-AI-Insurance-Actuarial`. Keep private until reviewing third-party permissions, privacy and history. It is source-only, not standalone runnable: input data, workbooks and outputs are intentionally omitted. After the actual PDF screenshots are ready, create an empty private repository with the same name. Run individually from the portfolio folder: `git init -b main`, `git add .`, `git status --short`, `git --no-pager diff --cached --stat`. Review files. Then `git commit -m "Add FIN360 AI insurance and actuarial analytics portfolio"`, `git remote add origin https://github.com/vijaykumbhar0057-hash/FIN360-AI-Insurance-Actuarial.git`, `git push -u origin main`. If repo exists, synchronize clean working tree and omit init and remote creation. Add profile README section after Module 8. GitHub allows six pins; keep all nine module links in the profile.

## Individual commands
From Module 9 folder: `python pipeline.py`, `python -m unittest discover -s tests -v`, `python run_sql.py`, `python verify_workbook.py`. `python build_powerbi.py` regenerates the bundled native template at standard Windows paths (does not update an existing installed report). `python build_workbook.py` is development-only (requires artifact_tool); default workbook is already included. Run analytical alternatives on a separate copy and validate before relying on them. The default installer is not a model recalibration tool.

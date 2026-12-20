# Remote Tech Job Tracker

A Python notebook by **Fawaz Mohammed Alwahidi** that helps job seekers find remote tech roles and see which skills appear in their filtered results.

## What it does

- Fetches active job listings from the Remotive public API.
- Parses publication dates and removes duplicate listing URLs.
- Filters by publication year, job category, title keywords, eligibility labels, and recency.
- Shows each listing's company, salary when provided, location requirements, and original link.
- Ranks jobs by the number of profile skills mentioned in the description, then by publication date.
- Summarizes skill mentions, skills outside your profile, and salary disclosure by category.
- Optionally compares the current feed with the previous saved snapshot and marks new listings.
- Exports the shortlist and skill summary as separate CSV files when enabled.

## Run locally on Windows

From the repository folder, run these commands in PowerShell. You'll need Python 3.11 and `curl.exe` on your PATH.

```powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 -m jupyterlab JobTracker.ipynb
```

Open [JobTracker.ipynb](JobTracker.ipynb) and select **Run All**. The default view shows software development, data and analytics, and IT listings published in the current calendar year.

## Customize the search

| Setting | What it controls |
| --- | --- |
| `YEAR` | Publication year. Defaults to the current year. |
| `CATEGORIES` | Categories to include. |
| `KEYWORDS` | Optional title terms, such as `("Python", "Junior", "Data Analyst")`. |
| `ELIGIBLE_LOCATIONS` | Optional terms to match in eligibility labels, such as `("Worldwide", "EMEA")`. |
| `LATEST_DAYS` | Optional limit to listings published within the last N days. |
| `EXCLUDE_TITLES` | Title terms to hide, such as Senior or Lead. |
| `JOB_TYPES` | Listing types to include, such as full-time or contract. |
| `MY_SKILLS` | Skills to use when ranking and annotating the shortlist. |
| `SALARY_ONLY` | Keep listings with salary information. |
| `SHOW_ROWS` | Maximum number of jobs to display. CSV exports include all matches. |
| `TRACK_CHANGES` | Save the Remotive feed's URLs locally and compare them on the next run. |
| `SAVE_CSV` | Export the shortlist and skill summary. |

## Track your applications locally

After discovering jobs in the notebook, save only the ones you want to follow. The standalone Python CLI uses SQLite and needs no extra packages or API calls. The database defaults to `~/.remote-tech-job-tracker/applications.sqlite3`, outside the repository. Use `--db PATH` before a command to select a different database. Keep databases and exported personal data out of Git.

```bash
python applications.py add https://example.com/job "Data Analyst" "Example Company"
python applications.py status 1 applied
python applications.py status 1 interview
python applications.py list --status interview
python applications.py history 1
python applications.py summary
python applications.py export my-applications.csv
```

To save one real listing from the notebook, set `SAVE_CSV = True`, run the notebook, then pass the generated shortlist filename and exact listing URL to `python applications.py save SHORTLIST.csv LISTING_URL`. Adding the same URL again preserves its existing status. Statuses: saved, applied, interview, offer, rejected, withdrawn. Status changes are recorded with UTC timestamps; changes are manual, not automatic. CSV exports do not overwrite existing files and neutralize formula-like cells. The database is local, not encrypted; protect it as you would any personal file.

Run the offline regression tests with `python -m unittest -v`. The tracker is independent of the notebook's live feed.

## Data source

[Remotive](https://remotive.com/remote-jobs/api) supplies the listings. Its public feed delays postings by 24 hours. Check the original listing to confirm where you can apply from. Skills are counted once per matching listing, whether the description calls them required or optional. A listing absent from a later snapshot may have been removed from the feed for any reason.

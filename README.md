# Remote Tech Job Tracker

A Python notebook by **Fawaz Mohammed Alwahidi** that helps job seekers find remote tech roles and see which skills appear in their filtered results.

## What it does

- Fetches active job listings from the Remotive public API.
- Parses publication dates and removes duplicate listing URLs.
- Filters by publication year, job category, title keywords, eligibility labels, and recency.
- Shows each listing's company, salary when provided, location requirements, and original link.
- Counts how many matched listings mention each tracked skill and optionally exports results to CSV.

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
| `SAVE_CSV` | Set to `True` to export the filtered listings. |

## Data source

[Remotive](https://remotive.com/remote-jobs/api) supplies the listings. Its public feed delays postings by 24 hours. Check the original listing to confirm where you can apply from. The skill counts describe the filtered listings returned by this source.

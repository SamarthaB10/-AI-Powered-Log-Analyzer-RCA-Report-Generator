# AI-Powered Log Analyzer & RCA Report Generator

A lightweight Python CLI tool that parses backend/application logs, groups repeated failures, classifies common error types, and generates both a Markdown RCA report and a machine-readable JSON summary.

This MVP uses Python, regular expressions, and rule-based classification. It does not require a paid LLM API.

## Features

- Parses `.log` and `.txt` style application logs
- Extracts timestamps, log levels, source modules, messages, exception types, API endpoints, and HTTP status codes where available
- Masks common secrets before report generation
- Groups repeated warning/error patterns
- Classifies errors into backend categories:
  - Authentication / Authorization Error
  - Validation Error
  - Database Error
  - Cloud / S3 Error
  - API Error
  - Deployment Error
  - File Processing Error
  - AI / LLM Error
- Generates suggested root causes and remediation steps
- Produces:
  - `report.md`
  - `summary.json`

## Project Structure

```text
Ai_LogAnalyzer/
  main.py
  parser.py
  classifier.py
  reporter.py
  sample_logs/
    app.log
    deployment_error.log
    ai_pipeline.log
  reports/
    report.md
    summary.json
  tests/
  README.md
  requirements.txt
```

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

The core tool only needs the Python standard library. The requirements file includes optional development/testing packages such as `pytest` and `rich`.

## Usage

Run the analyzer with an input log file and a Markdown output path:

```bash
python main.py --input sample_logs/app.log --output reports/report.md
```

Expected generated files:

```text
reports/report.md
reports/summary.json
```

You can also run it against the other included samples:

```bash
python main.py --input sample_logs/deployment_error.log --output reports/report.md
python main.py --input sample_logs/ai_pipeline.log --output reports/report.md
```

## Output

### Markdown RCA Report

The Markdown report includes:

- Executive summary
- Log statistics
- Top error groups
- Detailed error analysis
- Timeline of failures
- Suspected root causes
- Recommended debugging steps
- Raw masked error samples

### JSON Summary

The JSON summary is written to `summary.json` in the same folder as the Markdown report.

Example shape:

```json
{
  "generated_at": "2026-06-02T23:45:00",
  "total_lines": 5,
  "info_count": 1,
  "warning_count": 1,
  "error_count": 3,
  "unique_error_groups": 4,
  "most_frequent_error": "Cloud / S3 Error - AccessDenied",
  "top_errors": []
}
```

## How It Works

1. `parser.py` reads each log line and extracts structured fields using regular expressions.
2. `classifier.py` filters important log levels, groups similar errors, assigns categories, and attaches RCA suggestions.
3. `reporter.py` writes the Markdown report and JSON summary.
4. `main.py` provides the CLI entry point.

## What This Tool Detects Well

The tool works well for structured backend logs that include timestamps, log levels, source names, and recognizable exception or error keywords. It handles common categories such as S3 permission failures, database connection issues, validation errors, invalid tokens, deployment/runtime failures, and AI pipeline errors like rate limits or invalid JSON.

## Current Limitations

- Grouping is rule-based and may not perfectly merge errors with different exception names but the same root cause.
- Logs with unusual formats may only be partially parsed.
- RCA suggestions are static rule-based recommendations, not live environment diagnostics.
- Unit test files are present but still need real test coverage.

## Parsing Assumptions

- Most log lines start with `YYYY-MM-DD HH:MM:SS`.
- The log level appears after the timestamp.
- A source file or module appears after the log level when available.
- Exception names usually end in `Error` or `Exception`, or appear before a colon.
- Stack trace continuation lines belong to the previous parsed log entry.

## V2 Improvements

- Add stronger secret masking for AWS keys, JWT patterns, and long high-entropy strings
- Add real pytest coverage for parser, classifier, and reporter behavior
- Add `--top-n` and `--severity-threshold` CLI options
- Export CSV or HTML reports
- Improve grouping by normalizing IDs, filenames, URLs, and object paths
- Compare before/after deployment logs to detect new failures or spikes

## Most Challenging Part

The hardest part is balancing flexible parsing with useful grouping. Real logs are inconsistent, so the parser needs to accept imperfect input while still preserving enough structure for classification, frequency analysis, and RCA reporting.

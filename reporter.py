import json
import os
from datetime import datetime


def build_summary(parsed_logs, error_groups):
    info_count = sum(1 for entry in parsed_logs if entry.get("level") == "INFO")
    warning_count = sum(1 for entry in parsed_logs if entry.get("level") in ("WARN", "WARNING"))
    error_count = sum(
        1
        for entry in parsed_logs
        if entry.get("level") in ("ERROR", "CRITICAL", "FATAL")
    )

    top_errors = []
    for group in error_groups:
        top_errors.append({
            "name": f"{group['category']} - {group['exception_type'] or group['source']}",
            "category": group["category"],
            "severity": group["severity"],
            "source": group["source"],
            "exception_type": group["exception_type"] or None,
            "count": group["count"],
            "first_seen": group["first_seen"],
            "last_seen": group["last_seen"],
            "api_endpoint": group["api_endpoint"] or None,
            "http_status_code": group.get("http_status_code"),
            "suggested_root_cause": group["root_cause"],
            "suggested_remediation": group["target solution"],
        })

    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total_lines": len(parsed_logs),
        "info_count": info_count,
        "warning_count": warning_count,
        "error_count": error_count,
        "unique_error_groups": len(error_groups),
        "most_frequent_error": top_errors[0]["name"] if top_errors else None,
        "top_errors": top_errors,
    }


def generate_reports(error_groups, output_path, parsed_logs=None):
    parsed_logs = parsed_logs or []
    summary = build_summary(parsed_logs, error_groups)
    lines = []

    lines.append("# Log Analysis RCA Report")
    lines.append("")
    lines.append(f"Generated at: {datetime.now()}")
    lines.append("")
    lines.append("## 1. Executive Summary")
    lines.append("")

    lines.append(f"- **Total grouped issues:** {len(error_groups)}")
    lines.append(f"- **Total important log events:** {sum(group['count'] for group in error_groups)}")
    lines.append(f"- **Most frequent error:** {summary['most_frequent_error'] or 'N/A'}")
    lines.append("")
    lines.append("## 2. Log Statistics")
    lines.append("")
    lines.append("| Metric | Count |")
    lines.append("|---|---:|")
    lines.append(f"| Total log lines | {summary['total_lines']} |")
    lines.append(f"| Info logs | {summary['info_count']} |")
    lines.append(f"| Warnings | {summary['warning_count']} |")
    lines.append(f"| Errors | {summary['error_count']} |")
    lines.append(f"| Unique error groups | {summary['unique_error_groups']} |")
    lines.append("")

    if not error_groups:
        lines.append("No warning, error, critical, or fatal log entries were found.")
    else:
        lines.append("## 3. Top Error Groups")
        lines.append("")
        lines.append("| Error Group | Category | Severity | Count | First Seen | Last Seen |")
        lines.append("|---|---|---|---:|---|---|")
        for group in error_groups:
            group_name = f"{group['exception_type'] or group['source']} ({group['category']})"
            lines.append(
                f"| {group_name} | {group['category']} | {group['severity']} | "
                f"{group['count']} | {group['first_seen'] or 'unknown'} | {group['last_seen'] or 'unknown'} |"
            )
        lines.append("")
        lines.append("## 4. Detailed Error Analysis")
        lines.append("")

        for index, group in enumerate(error_groups, start=1):
            severity = group["severity"]
            category = group["category"]
            source = group["source"]
            exception_type = group["exception_type"] or "N/A"
            count = group["count"]
            first_seen = group["first_seen"] or "unknown"
            last_seen = group["last_seen"] or "unknown"
            api_endpoint = group["api_endpoint"] or "N/A"
            http_status_code = group.get("http_status_code") or "N/A"
            root_cause = group["root_cause"]
            solutions = group["target solution"]

            lines.append(f"### {index}. {category}")
            lines.append("")
            lines.append(f"- **Severity:** {severity}")
            lines.append(f"- **Source:** {source}")
            lines.append(f"- **Exception Type:** {exception_type}")
            lines.append(f"- **Occurrences:** {count}")
            lines.append(f"- **First Seen:** {first_seen}")
            lines.append(f"- **Last Seen:** {last_seen}")
            lines.append(f"- **API Endpoint:** {api_endpoint}")
            lines.append(f"- **HTTP Status Code:** {http_status_code}")
            lines.append("")

            lines.append("#### Probable Root Cause")
            lines.append("")
            lines.append(root_cause)
            lines.append("")

            lines.append("#### Evidence From Logs")
            lines.append("")

            for sample in group["samples"]:
                lines.append("```text")
                lines.append(sample)
                lines.append("```")
                lines.append("")

            lines.append("#### Suggested Remediation")
            lines.append("")
            lines.append(solutions)
            lines.append("")

        lines.append("## 5. Timeline of Failures")
        lines.append("")
        for group in error_groups:
            lines.append(
                f"- **{group['category']}** appeared from "
                f"{group['first_seen'] or 'unknown'} to {group['last_seen'] or 'unknown'}."
            )
        lines.append("")
        lines.append("## 6. Suspected Root Causes")
        lines.append("")
        for group in error_groups:
            lines.append(f"- **{group['category']}:** {group['root_cause']}")
        lines.append("")
        lines.append("## 7. Recommended Next Debugging Steps")
        lines.append("")
        for group in error_groups:
            lines.append(f"- **{group['category']}:** {group['target solution']}")
        lines.append("")
        lines.append("## 8. Raw Error Samples")
        lines.append("")
        for group in error_groups:
            lines.append(f"### {group['category']}")
            lines.append("")
            for sample in group["samples"]:
                lines.append("```text")
                lines.append(sample)
                lines.append("```")
                lines.append("")

    with open(output_path, "w", encoding="utf-8") as file:
        file.write("\n".join(lines))

    output_dir = os.path.dirname(output_path) or "."
    json_path = os.path.join(output_dir, "summary.json")
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)

    return json_path

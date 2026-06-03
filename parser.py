import re

def parse_log_file(inputFile):
    parsed_data = []
    current_entry = None

    # Refined regex: exception_type is now optional
    log_pattern = re.compile(
        r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+'
        r'(?P<level>DEBUG|INFO|WARN|WARNING|ERROR|CRITICAL|FATAL)\s+'
        r'(?P<source>\S+)\s+'
        r'(?:(?P<exception_type>[\w]+):\s+)?'
        r'(?P<message>.*)$',
        re.IGNORECASE
    )

    try:
        with open(inputFile, 'r', encoding='utf-8') as file:
            for line in file:
                line = maskSecrets(line.rstrip('\n'))

                if not line.strip():
                    continue

                matching_patterns = log_pattern.match(line)

                if matching_patterns:
                    if current_entry:
                        parsed_data.append(current_entry)

                    entry = matching_patterns.groupdict()
                    
                    # Fallback to helper if regex didn't capture exception in the 'exception_type' group
                    if not entry["exception_type"]:
                        entry["exception_type"] = extractExceptionType(entry["message"])
                        
                    entry["level"] = entry["level"].upper()
                    entry["source"] = entry["source"] or "unknown"
                    entry["api_endpoint"] = extractApiEndpoint(entry["message"])
                    entry["http_status_code"] = extractHttpStatusCode(entry["message"])
                    entry["raw"] = line

                    current_entry = entry
                else:
                    # Multi-line handling for stack traces
                    if current_entry:
                        current_entry["message"] += "\n" + line.strip()
                        current_entry["raw"] += "\n" + line
                    else:
                        # Fallback for lines that cannot don't have most
                        parsed_data.append({
                            "timestamp": "",
                            "level": "INFO",
                            "source": "unknown",
                            "message": line.strip(),
                            "exception_type": extractExceptionType(line),
                            "api_endpoint": extractApiEndpoint(line),
                            "http_status_code": extractHttpStatusCode(line),
                            "raw": line
                        })

        if current_entry:
            parsed_data.append(current_entry)

    except FileNotFoundError:
        print(f"File '{inputFile}' was not found")

    return parsed_data

def maskSecrets(file_line):
    # Masks sensitive keys and tokens
    return re.sub(
        r'\b(Bearer|key|token|api_key|password|secret)\b[:= ]+\S+',
        r'\1 [REDACTED]',
        file_line,
        flags=re.IGNORECASE
    )

def extractExceptionType(message):
    # Extracts exception names like AccessDenied or ValidationError
    match = re.search(r'\b([A-Za-z_][A-Za-z0-9_]*(?:Error|Exception))\b', message)
    return match.group(1) if match else ""

def extractApiEndpoint(message):
    # Extracts endpoints like /api/v1/users/profile
    match = re.search(r'\b(?:GET|POST|PUT|PATCH|DELETE)\s+(/[A-Za-z0-9_./{}?=&:-]*)', message)
    return match.group(1) if match else ""

def extractHttpStatusCode(message):
    # Extracts common HTTP status codes while avoiding arbitrary numbers.
    match = re.search(r'\b(?:HTTP[/ ]\d(?:\.\d)?\s*)?([1-5]\d{2})\b', message)
    return int(match.group(1)) if match else None

CATEGORY_RULES = {
    "Authentication / Authorization Error": [
        "invalid token",
        "unauthorized",
        "forbidden",
        "authentication",
        "authorization",
        "auth",
        "token",
        "jwt",
        "expired token",
        "access denied",
        "permission denied",
    ],

    "Validation Error": [
        "missing field",
        "invalid payload",
        "validation",
        "validate",
        "required field",
        "bad request",
        "invalid input",
        "malformed request",
        "schema validation",
        "type error",
    ],

    "Database Error": [
        "connection refused",
        "timeout",
        "timed out",
        "integrity error",
        "database",
        "db",
        "sql",
        "mysql",
        "postgres",
        "postgresql",
        "mongodb",
        "duplicate key",
        "foreign key",
        "deadlock",
        "connection pool",
        "query failed",
    ],

    "Cloud / S3 Error": [
        "accessdenied",
        "access denied",
        "nosuchbucket",
        "no such bucket",
        "putobject failed",
        "put object failed",
        "s3",
        "bucket",
        "aws",
        "cloud storage",
        "object storage",
        "upload failed",
        "download failed",
    ],

    "API Error": [
        "404",
        "500",
        "502",
        "503",
        "api",
        "http",
        "endpoint",
        "request failed",
        "bad gateway",
        "service unavailable",
        "internal server error",
        "not found",
        "response error",
    ],

    "Deployment Error": [
        "container stopped",
        "port binding failed",
        "deployment",
        "deploy",
        "docker",
        "container",
        "kubernetes",
        "pod failed",
        "crashloopbackoff",
        "imagepullbackoff",
        "port already in use",
        "bind failed",
    ],

    "File Processing Error": [
        "file not found",
        "unsupported format",
        "filenotfound",
        "no such file",
        "file processing",
        "parse failed",
        "failed to read",
        "failed to write",
        "invalid file",
        "corrupt file",
        "empty file",
    ],

    "AI / LLM Error": [
        "model timeout",
        "invalid json",
        "rate limit",
        "llm",
        "ai model",
        "openai",
        "model failed",
        "completion failed",
        "prompt",
        "context length",
        "max tokens",
        "quota exceeded",
    ],
}
RCA_RECOMMENDATIONS = {
    "Authentication / Authorization Error": {
        "root_cause": "The request is likely failing because of invalid credentials, expired tokens, missing permissions, or an authorization misconfiguration.",
        "remediation": "Verify the token or credentials, check user permissions, confirm authentication middleware settings, and review recent access-control changes.",
    },

    "Validation Error": {
        "root_cause": "The application received data that does not match the expected format, schema, or required fields.",
        "remediation": "Check the request payload, required fields, validation rules, and client-side input formatting.",
    },

    "Database Error": {
        "root_cause": "The application is likely failing while connecting to the database, running a query, or enforcing database constraints.",
        "remediation": "Check database availability, credentials, connection strings, connection pool limits, schema constraints, and slow or failing queries.",
    },

    "Cloud / S3 Error": {
        "root_cause": "The application is likely failing while accessing a cloud storage resource such as an S3 bucket or object.",
        "remediation": "Verify bucket names, object keys, IAM permissions, region configuration, credentials, and cloud storage availability.",
    },

    "API Error": {
        "root_cause": "The application is likely failing while calling an internal or external API endpoint.",
        "remediation": "Check endpoint URLs, upstream service health, HTTP status codes, request/response formats, retries, and timeout settings.",
    },

    "Deployment Error": {
        "root_cause": "The service may be failing because of a deployment, container, port binding, or runtime environment issue.",
        "remediation": "Check container status, deployment logs, port configuration, environment variables, image versions, and orchestration events.",
    },

    "File Processing Error": {
        "root_cause": "The application is likely failing while reading, writing, parsing, or validating a file.",
        "remediation": "Verify file paths, file existence, permissions, supported formats, file size, and whether the file is corrupted or empty.",
    },

    "AI / LLM Error": {
        "root_cause": "The application is likely failing while calling or processing output from an AI/LLM component.",
        "remediation": "Check model timeout settings, rate limits, prompt size, JSON parsing logic, response validation, and provider quota limits.",
    },

    "Unknown Error": {
        "root_cause": "The exact root cause cannot be determined from the available log message.",
        "remediation": "Review surrounding logs, inspect the stack trace, reproduce the issue, and add more detailed logging around this failure path.",
    },
}
def classify_errors(Logs: list): 
    all_groups = {}
   
    IMPORTANT_LEVELS = ["WARN", "WARNING", "ERROR", "CRITICAL", "FATAL"] #Not really trying to summarize every log, just the import warnings and failuers 
    for entry in Logs:
        level = entry["level"].upper()
        if level not in IMPORTANT_LEVELS: continue 
         
        source = entry.get("source", "unknown")
        exception_type = entry.get("exception_type","")
        message = entry.get("message","")
        category = classify_category(f"{source} {message}", exception_type)
        timestamp = entry.get("timestamp", "")
        api_endpoint = entry.get("api_endpoint", "")
        http_status_code = entry.get("http_status_code")
        if exception_type: 
            group_key = f"{source}:{exception_type}"
        else: 
            group_key = f"{source}:{category}"
            

        if group_key not in all_groups: 
            all_groups[group_key]= {
                "category": category,
                "source": source,
                "exception_type": exception_type,
                "count": 0,
                "severity": level,
                "first_seen": timestamp,
                "last_seen": timestamp,
                "api_endpoint": api_endpoint,
                "http_status_code": http_status_code,
                "samples": [],
                "root_cause": RCA_RECOMMENDATIONS[category]["root_cause"],
                "target solution": RCA_RECOMMENDATIONS[category]["remediation"],
            }
        
        all_groups[group_key]["count"] +=1
        all_groups[group_key]["severity"]= higher_severity(all_groups[group_key]["severity"],level)
        all_groups[group_key]["last_seen"] = timestamp
        if not all_groups[group_key]["http_status_code"] and http_status_code:
            all_groups[group_key]["http_status_code"] = http_status_code
        if len(all_groups[group_key]["samples"]) < 3: 
            all_groups[group_key]["samples"].append(message)
        
    error_groups = list(all_groups.values())
    error_groups.sort(key=lambda group: (severity_rank(group["severity"]), group["count"]),reverse=True)

    return error_groups




def classify_category(message:str,exception_type:str = ""): 
    text = f"{message.lower()} {exception_type.lower()}"

    if any(signal in text for signal in ["s3", "bucket", "putobject", "nosuchbucket", "aws"]):
        return "Cloud / S3 Error"

    if any(signal in text for signal in ["llm", "openai", "model", "prompt", "embedding", "jsondecodeerror", "ratelimiterror"]):
        return "AI / LLM Error"

    if any(signal in text for signal in ["container", "deployment", "docker", "kubernetes", "port ", "health check", "instance stopped"]):
        return "Deployment Error"
    
    for category,kws in CATEGORY_RULES.items(): 
        for kw in kws: 
            if kw in text:
                return category 
    
    else:
        return "Unknown Error" 


def severity_rank(level):
    ranks = {
        "WARN": 1,
        "WARNING": 1,
        "ERROR": 2,
        "CRITICAL": 3,
        "FATAL": 4,
    }

    return ranks.get(level.upper(), 0)

def higher_severity(current, new):
    if severity_rank(new) > severity_rank(current):
        return new
    return current

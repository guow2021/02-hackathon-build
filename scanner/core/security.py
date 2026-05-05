import re

SECRET_PATTERNS = [
    (r'(?i)(api[_-]?key|apikey)\s*[=:]\s*["\']([A-Za-z0-9_\-]{16,})["\']', 'Hardcoded API key'),
    (r'(?i)(password|passwd|pwd)\s*[=:]\s*["\']([^"\']{6,})["\']', 'Hardcoded password'),
    (r'(?i)(secret[_-]?key|secret)\s*[=:]\s*["\']([A-Za-z0-9_\-]{16,})["\']', 'Hardcoded secret'),
    (r'(?i)(token|auth[_-]?token)\s*[=:]\s*["\']([A-Za-z0-9_\-\.]{20,})["\']', 'Hardcoded token'),
    (r'(?i)(aws[_-]?access[_-]?key|aws[_-]?secret)\s*[=:]\s*["\']([A-Z0-9]{16,})["\']', 'AWS credentials'),
    (r'(?i)(private[_-]?key)\s*[=:]\s*["\']([A-Za-z0-9_\-]{16,})["\']', 'Hardcoded private key'),
    (r'-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----', 'Embedded private key'),
]

DANGEROUS_FUNCTIONS = {
    'Python': [
        (r'\beval\s*\(', 'Use of eval()'),
        (r'\bexec\s*\(', 'Use of exec()'),
        (r'\b__import__\s*\(', 'Dynamic import via __import__'),
        (r'\bpickle\.loads?\s*\(', 'Unsafe pickle deserialization'),
        (r'\bsubprocess\.call\s*\(.*shell\s*=\s*True', 'Shell injection risk: subprocess with shell=True'),
        (r'\bos\.system\s*\(', 'Use of os.system()'),
    ],
    'JavaScript': [
        (r'\beval\s*\(', 'Use of eval()'),
        (r'\bnew Function\s*\(', 'Use of Function constructor'),
        (r'\bdocument\.write\s*\(', 'Use of document.write()'),
        (r'innerHTML\s*=', 'Direct innerHTML assignment (XSS risk)'),
    ],
    'TypeScript': [
        (r'\beval\s*\(', 'Use of eval()'),
        (r'\bnew Function\s*\(', 'Use of Function constructor'),
        (r'innerHTML\s*=', 'Direct innerHTML assignment (XSS risk)'),
    ],
}


def scan_security(file_info: dict) -> list[dict]:
    content = file_info.get('content', '')
    lang = file_info['language']
    issues = []
    lines = content.splitlines()

    for i, line in enumerate(lines, 1):
        for pattern, description in SECRET_PATTERNS:
            if re.search(pattern, line):
                issues.append({
                    'type': 'secret',
                    'severity': 'critical',
                    'line': i,
                    'message': description,
                })

    dangerous = DANGEROUS_FUNCTIONS.get(lang, [])
    for i, line in enumerate(lines, 1):
        for pattern, description in dangerous:
            if re.search(pattern, line):
                issues.append({
                    'type': 'dangerous_function',
                    'severity': 'error',
                    'line': i,
                    'message': description,
                })

    return issues

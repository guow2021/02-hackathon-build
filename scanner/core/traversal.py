import os
from pathlib import Path

IGNORE_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', '.mypy_cache',
               'dist', 'build', '.next', '.nuxt', 'coverage', '.pytest_cache'}

LANGUAGE_MAP = {
    '.py': 'Python', '.js': 'JavaScript', '.ts': 'TypeScript', '.jsx': 'JavaScript',
    '.tsx': 'TypeScript', '.java': 'Java', '.go': 'Go', '.rb': 'Ruby', '.rs': 'Rust',
    '.cpp': 'C++', '.cc': 'C++', '.c': 'C', '.h': 'C/C++ Header', '.cs': 'C#',
    '.php': 'PHP', '.swift': 'Swift', '.kt': 'Kotlin', '.scala': 'Scala',
    '.sh': 'Shell', '.bash': 'Shell', '.zsh': 'Shell', '.html': 'HTML',
    '.css': 'CSS', '.scss': 'CSS', '.sass': 'CSS', '.sql': 'SQL',
    '.yaml': 'YAML', '.yml': 'YAML', '.json': 'JSON', '.xml': 'XML',
    '.md': 'Markdown', '.r': 'R', '.R': 'R', '.dart': 'Dart', '.lua': 'Lua',
}


def detect_language(path: str) -> str:
    ext = Path(path).suffix.lower()
    return LANGUAGE_MAP.get(ext, 'Unknown')


def walk_codebase(root: str) -> list[dict]:
    files = []
    root_path = Path(root).resolve()

    for dirpath, dirnames, filenames in os.walk(root_path):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS and not d.startswith('.')]

        for filename in filenames:
            filepath = Path(dirpath) / filename
            ext = filepath.suffix.lower()
            if ext not in LANGUAGE_MAP and ext not in {'.txt', '.cfg', '.ini', '.toml', '.lock'}:
                continue
            try:
                stat = filepath.stat()
                files.append({
                    'path': str(filepath),
                    'relative_path': str(filepath.relative_to(root_path)),
                    'language': detect_language(str(filepath)),
                    'size': stat.st_size,
                })
            except (PermissionError, OSError):
                continue

    return files

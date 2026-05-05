# /scan-validate

Run the code scanner on the current project, validate JSON output schema, and show a quality summary.

This is the feedback loop command — run it after every code change to catch regressions.

```bash
python scan.py . --output /tmp/scan_validate.json 2>/dev/null && python -c "
import json
d = json.load(open('/tmp/scan_validate.json'))
required = ['scanId', 'timestamp', 'repository', 'files', 'qualityScore', 'grade']
missing = [k for k in required if k not in d]
if missing:
    print(f'SCHEMA ERROR - missing keys: {missing}')
else:
    r = d['repository']
    print(f'Grade: {d[\"grade\"]} ({d[\"qualityScore\"]}/100)')
    print(f'Files: {r[\"totalFiles\"]} | Lines: {r[\"totalLines\"]:,}')
    print(f'Languages: {list(r[\"languages\"].keys())}')
    a = d['analysis']
    print(f'Security issues: {a[\"total_security_issues\"]} | Smells: {a[\"total_smells\"]} | Dup blocks: {a[\"duplicates\"][\"total_duplicate_blocks\"]}')
"
```

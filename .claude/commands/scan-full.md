# /scan-full

Run a full scan on `$ARGUMENTS` (a directory path) and open the HTML report.

Usage: `/scan-full /path/to/codebase`

```bash
TARGET="${ARGUMENTS:-.}"
python scan.py "$TARGET" --summary --html /tmp/scan_full_report.html --output /tmp/scan_full_report.json && open /tmp/scan_full_report.html
```

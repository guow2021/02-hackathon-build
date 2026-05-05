#!/usr/bin/env python3
"""Code scanner CLI — walks a codebase and extracts quality metrics."""

import argparse
import sys
import os
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scanner.core.traversal import walk_codebase
from scanner.core.metrics import analyze_file
from scanner.core.complexity import analyze_complexity
from scanner.core.smells import analyze_smells
from scanner.core.security import scan_security
from scanner.core.duplicates import find_duplicates
from scanner.core.quality import calculate_quality_score
from scanner.reports.json_report import generate_json
from scanner.reports.html_report import generate_html


def scan(root: str, verbose: bool = False) -> dict:
    print(f"Scanning: {root}", file=sys.stderr)

    raw_files = walk_codebase(root)
    print(f"Found {len(raw_files)} files", file=sys.stderr)

    analyzed = []
    for file_info in raw_files:
        if verbose:
            print(f"  Analyzing: {file_info['relative_path']}", file=sys.stderr)
        af = analyze_file(file_info)
        af['complexity'] = analyze_complexity(af)
        af['smells'] = analyze_smells(af)
        af['security_issues'] = scan_security(af)
        analyzed.append(af)

    print("Running duplication analysis...", file=sys.stderr)
    duplicates = find_duplicates(analyzed)

    languages = defaultdict(lambda: {'files': 0, 'lines': 0})
    for f in analyzed:
        lang = f['language']
        languages[lang]['files'] += 1
        languages[lang]['lines'] += f['metrics']['loc']

    total_files = len(analyzed)
    total_lines = sum(f['metrics']['loc'] for f in analyzed)
    total_smells = sum(len(f.get('smells', [])) for f in analyzed)
    total_security = sum(len(f.get('security_issues', [])) for f in analyzed)

    flagged_count = sum(f.get('complexity', {}).get('flagged_count', 0) for f in analyzed)
    avg_complexity = (
        sum(f.get('complexity', {}).get('avg_complexity', 0) for f in analyzed) / max(total_files, 1)
    )

    analysis = {
        'root': os.path.abspath(root),
        'files': analyzed,
        'total_files': total_files,
        'total_lines': total_lines,
        'languages': dict(languages),
        'duplicates': duplicates,
        'total_smells': total_smells,
        'total_security_issues': total_security,
        'complexity_summary': {
            'flagged_count': flagged_count,
            'avg_complexity': round(avg_complexity, 2),
        },
    }

    analysis['quality'] = calculate_quality_score(analysis)
    return analysis


def main():
    parser = argparse.ArgumentParser(description='Code Scanner — analyze code quality metrics')
    parser.add_argument('path', help='Directory to scan')
    parser.add_argument('--output', '-o', help='JSON output file path')
    parser.add_argument('--html', help='HTML report output path')
    parser.add_argument('--verbose', '-v', action='store_true', help='Show per-file progress')
    parser.add_argument('--summary', action='store_true', help='Print text summary to stdout')
    args = parser.parse_args()

    if not os.path.isdir(args.path):
        print(f"Error: '{args.path}' is not a directory", file=sys.stderr)
        sys.exit(1)

    analysis = scan(args.path, verbose=args.verbose)

    json_output = generate_json(analysis, output_path=args.output)
    if args.output:
        print(f"JSON report: {args.output}", file=sys.stderr)

    if args.html:
        generate_html(analysis, output_path=args.html)
        print(f"HTML report: {args.html}", file=sys.stderr)

    if args.summary:
        q = analysis['quality']
        print(f"\n{'='*50}")
        print(f"  Code Quality Report")
        print(f"{'='*50}")
        print(f"  Grade:          {q['grade']} ({q['score']}/100)")
        print(f"  Files:          {analysis['total_files']}")
        print(f"  Total Lines:    {analysis['total_lines']:,}")
        print(f"  Languages:      {', '.join(analysis['languages'].keys())}")
        print(f"  Security Issues:{analysis['total_security_issues']}")
        print(f"  Code Smells:    {analysis['total_smells']}")
        print(f"  Dup Blocks:     {analysis['duplicates'].get('total_duplicate_blocks', 0)}")
        print(f"{'='*50}\n")
    else:
        print(json_output)


if __name__ == '__main__':
    main()

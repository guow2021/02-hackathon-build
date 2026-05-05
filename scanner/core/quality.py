def calculate_quality_score(analysis: dict) -> dict:
    score = 100.0

    # Complexity penalty (30%)
    complexity_data = analysis.get('complexity', {})
    flagged = complexity_data.get('flagged_count', 0)
    total_funcs = max(sum(
        f['metrics'].get('functions', 0)
        for f in analysis.get('files', [])
    ), 1)
    complexity_ratio = min(flagged / total_funcs, 1.0)
    score -= complexity_ratio * 30

    # Duplication penalty (25%)
    dup_pct = analysis.get('duplicates', {}).get('duplication_percentage', 0)
    score -= min(dup_pct / 100, 1.0) * 25

    # Code smells penalty (25%)
    total_smells = sum(len(f.get('smells', [])) for f in analysis.get('files', []))
    total_files = max(len(analysis.get('files', [])), 1)
    smells_per_file = total_smells / total_files
    score -= min(smells_per_file / 5, 1.0) * 25

    # Security issues penalty (20%)
    critical = sum(
        1 for f in analysis.get('files', [])
        for issue in f.get('security_issues', [])
        if issue['severity'] == 'critical'
    )
    errors = sum(
        1 for f in analysis.get('files', [])
        for issue in f.get('security_issues', [])
        if issue['severity'] == 'error'
    )
    security_penalty = min((critical * 10 + errors * 3) / 20, 1.0) * 20
    score -= security_penalty

    score = max(0, min(100, score))
    rounded = round(score)

    if rounded >= 90:
        grade = 'A'
    elif rounded >= 80:
        grade = 'B'
    elif rounded >= 70:
        grade = 'C'
    elif rounded >= 60:
        grade = 'D'
    else:
        grade = 'F'

    return {'score': rounded, 'grade': grade}

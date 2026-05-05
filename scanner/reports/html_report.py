import json


def generate_html(analysis: dict, output_path: str = None) -> str:
    quality = analysis['quality']
    grade_color = {'A': '#22c55e', 'B': '#84cc16', 'C': '#f59e0b', 'D': '#f97316', 'F': '#ef4444'}
    color = grade_color.get(quality['grade'], '#6b7280')

    lang_data = analysis.get('languages', {})
    lang_labels = json.dumps(list(lang_data.keys()))
    lang_values = json.dumps([v['lines'] for v in lang_data.values()])

    top_files = sorted(analysis['files'], key=lambda f: f['metrics']['loc'], reverse=True)[:10]
    top_complex = sorted(
        analysis['files'],
        key=lambda f: f.get('complexity', {}).get('max_complexity', 0),
        reverse=True
    )[:5]

    smells_by_type = {}
    for f in analysis['files']:
        for s in f.get('smells', []):
            smells_by_type[s['type']] = smells_by_type.get(s['type'], 0) + 1
    smell_labels = json.dumps(list(smells_by_type.keys()))
    smell_values = json.dumps(list(smells_by_type.values()))

    files_rows = ''
    for f in top_files:
        smells_count = len(f.get('smells', []))
        sec_count = len(f.get('security_issues', []))
        sec_class = 'text-red-600 font-bold' if sec_count > 0 else ''
        files_rows += f'''
        <tr class="border-b hover:bg-gray-50">
            <td class="py-2 px-4 text-sm font-mono">{f["relative_path"]}</td>
            <td class="py-2 px-4 text-sm">{f["language"]}</td>
            <td class="py-2 px-4 text-sm text-right">{f["metrics"]["loc"]}</td>
            <td class="py-2 px-4 text-sm text-right">{f["metrics"]["functions"]}</td>
            <td class="py-2 px-4 text-sm text-right">{f.get("complexity", {}).get("avg_complexity", 0)}</td>
            <td class="py-2 px-4 text-sm text-right">{smells_count}</td>
            <td class="py-2 px-4 text-sm text-right {sec_class}">{sec_count}</td>
        </tr>'''

    complexity_rows = ''
    for f in top_complex:
        max_c = f.get('complexity', {}).get('max_complexity', 0)
        if max_c == 0:
            continue
        badge = f'<span class="px-2 py-1 rounded text-xs font-bold text-white" style="background:{"#ef4444" if max_c > 15 else "#f59e0b" if max_c > 10 else "#22c55e"}">{max_c}</span>'
        complexity_rows += f'''
        <tr class="border-b hover:bg-gray-50">
            <td class="py-2 px-4 text-sm font-mono">{f["relative_path"]}</td>
            <td class="py-2 px-4 text-sm">{f["language"]}</td>
            <td class="py-2 px-4 text-sm text-center">{badge}</td>
            <td class="py-2 px-4 text-sm text-right">{f.get("complexity", {}).get("flagged_count", 0)}</td>
        </tr>'''

    sec_issues = []
    for f in analysis['files']:
        for issue in f.get('security_issues', []):
            sec_issues.append((f['relative_path'], issue))
    sec_rows = ''
    for path, issue in sec_issues[:20]:
        sev_color = {'critical': '#ef4444', 'error': '#f97316', 'warning': '#f59e0b'}.get(issue['severity'], '#6b7280')
        sec_rows += f'''
        <tr class="border-b hover:bg-gray-50">
            <td class="py-2 px-4 text-sm font-mono">{path}</td>
            <td class="py-2 px-4 text-sm text-right">{issue["line"]}</td>
            <td class="py-2 px-4 text-sm"><span class="px-2 py-1 rounded text-xs font-bold text-white" style="background:{sev_color}">{issue["severity"].upper()}</span></td>
            <td class="py-2 px-4 text-sm">{issue["message"]}</td>
        </tr>'''

    dup = analysis.get('duplicates', {})

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Code Scanner Report</title>
<script src="https://cdn.tailwindcss.com"></script>
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body class="bg-gray-100 font-sans">
<div class="max-w-7xl mx-auto p-6">
  <div class="bg-white rounded-xl shadow p-6 mb-6">
    <h1 class="text-3xl font-bold text-gray-800 mb-1">Code Scanner Report</h1>
    <p class="text-gray-500 text-sm">{analysis["root"]}</p>
  </div>

  <!-- Summary Cards -->
  <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
    <div class="bg-white rounded-xl shadow p-5 text-center">
      <div class="text-4xl font-bold" style="color:{color}">{quality["grade"]}</div>
      <div class="text-gray-500 text-sm mt-1">Quality Grade</div>
      <div class="text-2xl font-semibold text-gray-700">{quality["score"]}/100</div>
    </div>
    <div class="bg-white rounded-xl shadow p-5 text-center">
      <div class="text-4xl font-bold text-blue-600">{analysis["total_files"]}</div>
      <div class="text-gray-500 text-sm mt-1">Total Files</div>
    </div>
    <div class="bg-white rounded-xl shadow p-5 text-center">
      <div class="text-4xl font-bold text-indigo-600">{analysis["total_lines"]:,}</div>
      <div class="text-gray-500 text-sm mt-1">Total Lines</div>
    </div>
    <div class="bg-white rounded-xl shadow p-5 text-center">
      <div class="text-4xl font-bold text-red-500">{analysis.get("total_security_issues", 0)}</div>
      <div class="text-gray-500 text-sm mt-1">Security Issues</div>
    </div>
  </div>

  <!-- Charts Row -->
  <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
    <div class="bg-white rounded-xl shadow p-5">
      <h2 class="font-semibold text-gray-700 mb-3">Language Distribution</h2>
      <canvas id="langChart" height="200"></canvas>
    </div>
    <div class="bg-white rounded-xl shadow p-5">
      <h2 class="font-semibold text-gray-700 mb-3">Code Smells by Type</h2>
      <canvas id="smellChart" height="200"></canvas>
    </div>
    <div class="bg-white rounded-xl shadow p-5">
      <h2 class="font-semibold text-gray-700 mb-3">Quality Breakdown</h2>
      <canvas id="qualityChart" height="200"></canvas>
    </div>
  </div>

  <!-- Duplication Summary -->
  <div class="bg-white rounded-xl shadow p-5 mb-6">
    <h2 class="font-semibold text-gray-700 mb-3">Duplication Analysis</h2>
    <div class="grid grid-cols-3 gap-4 text-center">
      <div><div class="text-2xl font-bold text-orange-500">{dup.get("total_duplicate_blocks", 0)}</div><div class="text-sm text-gray-500">Duplicate Blocks</div></div>
      <div><div class="text-2xl font-bold text-orange-500">{dup.get("duplication_percentage", 0)}%</div><div class="text-sm text-gray-500">Duplication Rate</div></div>
      <div><div class="text-2xl font-bold text-gray-700">{analysis.get("total_smells", 0)}</div><div class="text-sm text-gray-500">Code Smells</div></div>
    </div>
  </div>

  <!-- Files Table -->
  <div class="bg-white rounded-xl shadow p-5 mb-6 overflow-x-auto">
    <h2 class="font-semibold text-gray-700 mb-3">Top Files by Size</h2>
    <table class="w-full text-left">
      <thead><tr class="border-b-2 text-gray-600 text-sm">
        <th class="py-2 px-4">File</th><th class="py-2 px-4">Language</th>
        <th class="py-2 px-4 text-right">LOC</th><th class="py-2 px-4 text-right">Functions</th>
        <th class="py-2 px-4 text-right">Complexity</th><th class="py-2 px-4 text-right">Smells</th>
        <th class="py-2 px-4 text-right">Security</th>
      </tr></thead>
      <tbody>{files_rows}</tbody>
    </table>
  </div>

  <!-- Complexity Table -->
  <div class="bg-white rounded-xl shadow p-5 mb-6 overflow-x-auto">
    <h2 class="font-semibold text-gray-700 mb-3">High Complexity Files</h2>
    <table class="w-full text-left">
      <thead><tr class="border-b-2 text-gray-600 text-sm">
        <th class="py-2 px-4">File</th><th class="py-2 px-4">Language</th>
        <th class="py-2 px-4 text-center">Max Complexity</th><th class="py-2 px-4 text-right">Flagged Functions</th>
      </tr></thead>
      <tbody>{complexity_rows if complexity_rows else "<tr><td colspan='4' class='py-4 text-center text-gray-400'>No high complexity detected</td></tr>"}</tbody>
    </table>
  </div>

  <!-- Security Table -->
  <div class="bg-white rounded-xl shadow p-5 mb-6 overflow-x-auto">
    <h2 class="font-semibold text-gray-700 mb-3">Security Issues</h2>
    <table class="w-full text-left">
      <thead><tr class="border-b-2 text-gray-600 text-sm">
        <th class="py-2 px-4">File</th><th class="py-2 px-4 text-right">Line</th>
        <th class="py-2 px-4">Severity</th><th class="py-2 px-4">Issue</th>
      </tr></thead>
      <tbody>{sec_rows if sec_rows else "<tr><td colspan='4' class='py-4 text-center text-gray-400'>No security issues found</td></tr>"}</tbody>
    </table>
  </div>
</div>

<script>
const langCtx = document.getElementById('langChart').getContext('2d');
new Chart(langCtx, {{
  type: 'doughnut',
  data: {{
    labels: {lang_labels},
    datasets: [{{ data: {lang_values}, backgroundColor: ['#3b82f6','#10b981','#f59e0b','#ef4444','#8b5cf6','#ec4899','#06b6d4','#84cc16'] }}]
  }},
  options: {{ plugins: {{ legend: {{ position: 'bottom', labels: {{ font: {{ size: 11 }} }} }} }} }}
}});

const smellCtx = document.getElementById('smellChart').getContext('2d');
new Chart(smellCtx, {{
  type: 'bar',
  data: {{
    labels: {smell_labels},
    datasets: [{{ label: 'Count', data: {smell_values}, backgroundColor: '#f59e0b' }}]
  }},
  options: {{ plugins: {{ legend: {{ display: false }} }}, scales: {{ y: {{ beginAtZero: true }} }} }}
}});

const qCtx = document.getElementById('qualityChart').getContext('2d');
new Chart(qCtx, {{
  type: 'radar',
  data: {{
    labels: ['Complexity', 'Duplication', 'Code Smells', 'Security', 'Overall'],
    datasets: [{{
      label: 'Score',
      data: [
        {max(0, 100 - analysis.get("complexity_summary", {}).get("flagged_count", 0) * 5)},
        {max(0, 100 - dup.get("duplication_percentage", 0))},
        {max(0, 100 - analysis.get("total_smells", 0) * 2)},
        {max(0, 100 - analysis.get("total_security_issues", 0) * 10)},
        {quality["score"]}
      ],
      fill: true,
      backgroundColor: 'rgba(59,130,246,0.2)',
      borderColor: '#3b82f6',
    }}]
  }},
  options: {{ scales: {{ r: {{ beginAtZero: true, max: 100 }} }} }}
}});
</script>
</body>
</html>'''

    if output_path:
        with open(output_path, 'w') as f:
            f.write(html)
    return html

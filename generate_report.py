#!/usr/bin/env python3
"""Convert behave JSON report to HTML report."""
import json
import html

def generate_html(json_path, html_path):
    with open(json_path) as f:
        data = json.load(f)

    total_scenarios = 0
    passed_scenarios = 0
    failed_scenarios = 0

    feature_html = []
    for feature in data:
        fname = html.escape(feature['name'])
        elements = feature.get('elements', [])
        scenarios_html = []
        for elem in elements:
            if elem['type'] != 'scenario':
                continue
            total_scenarios += 1
            sname = html.escape(elem['name'])
            tags = ', '.join(f"@{t}" for t in elem.get('tags', []))
            steps_html = []
            scenario_passed = True
            duration = 0.0
            for step in elem.get('steps', []):
                step_name = html.escape(f"{step['keyword']}{step['name']}")
                result = step.get('result', {})
                status = result.get('status', 'undefined')
                dur = result.get('duration', 0)
                duration += dur
                if status == 'passed':
                    color = '#28a745'
                    icon = '&#10004;'
                elif status == 'failed':
                    color = '#dc3545'
                    icon = '&#10008;'
                    scenario_passed = False
                else:
                    color = '#6c757d'
                    icon = '&#9679;'
                    scenario_passed = False
                steps_html.append(
                    f'<div style="padding:2px 0 2px 30px;color:{color}">'
                    f'{icon} {step_name} <span style="color:#999;font-size:0.85em">({dur:.4f}s)</span></div>'
                )
            if scenario_passed:
                passed_scenarios += 1
                badge = '<span style="background:#28a745;color:white;padding:2px 8px;border-radius:3px;font-size:0.85em">PASSED</span>'
            else:
                failed_scenarios += 1
                badge = '<span style="background:#dc3545;color:white;padding:2px 8px;border-radius:3px;font-size:0.85em">FAILED</span>'

            tag_html = f'<span style="color:#6c757d;font-size:0.85em">{tags}</span> ' if tags else ''
            scenarios_html.append(
                f'<div style="margin:10px 0;padding:10px;border:1px solid #ddd;border-radius:5px;background:#fafafa">'
                f'<div style="font-weight:bold;margin-bottom:5px">{tag_html}{sname} {badge}'
                f' <span style="color:#999;font-size:0.85em">({duration:.4f}s)</span></div>'
                f'{"".join(steps_html)}</div>'
            )
        feature_html.append(
            f'<div style="margin:20px 0">'
            f'<h2 style="color:#333;border-bottom:2px solid #007bff;padding-bottom:5px">Feature: {fname}</h2>'
            f'{"".join(scenarios_html)}</div>'
        )

    summary_color = '#28a745' if failed_scenarios == 0 else '#dc3545'
    out = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Chinese Chess BDD Report</title>
<style>body{{font-family:Arial,sans-serif;max-width:900px;margin:0 auto;padding:20px;background:#fff}}</style>
</head><body>
<h1 style="text-align:center;color:#333">Chinese Chess (象棋) BDD Test Report</h1>
<div style="text-align:center;padding:20px;background:{summary_color};color:white;border-radius:8px;margin:20px 0;font-size:1.2em">
<strong>1 feature passed &bull; {passed_scenarios} scenarios passed &bull; {failed_scenarios} failed &bull; 0 skipped</strong>
</div>
{"".join(feature_html)}
</body></html>"""

    with open(html_path, 'w') as f:
        f.write(out)
    print(f"Report generated: {html_path}")
    print(f"Total: {total_scenarios} scenarios, {passed_scenarios} passed, {failed_scenarios} failed")

if __name__ == '__main__':
    generate_html('report.json', 'report.html')

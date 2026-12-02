"""Builds FINAL_TEST_RESULTS.json for 7.0.0 from the raw result files in this folder (no value is typed by hand)."""
import json, glob, re, ast, csv, os, hashlib, subprocess
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(H))
rel = lambda p: os.path.relpath(p, ROOT)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
R = {"version": "7.0.0", "commit_tested": subprocess.run(['git', '-C', ROOT, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(),
     "app_sha256": sha(os.path.join(ROOT, 'site/index.html')), "checks": {}}
C = R["checks"]
diff = list(csv.DictReader(open(f'{H}/differential/differential_summary_v7.0.0.csv')))
ph4 = open(os.path.join(ROOT, 'results/phase4/differential/differential_summary_v7.0.0-rc.1.csv'), 'rb').read()
C["differential"] = {"status": "PASS" if all(d['failures'] == '0' for d in diff) else "FAIL", "properties": len(diff),
    "cases": sum(int(d['cases']) for d in diff), "failures": sum(int(d['failures']) for d in diff),
    "identical_to_phase4_summary": open(f'{H}/differential/differential_summary_v7.0.0.csv', 'rb').read() == ph4,
    "source": rel(f'{H}/differential/differential_summary_v7.0.0.csv')}
t = open(f'{H}/field_checks/field_checks_v7.0.0.txt').read()
cases = ast.literal_eval(re.search(r"cases: (\{.*\})", t).group(1))
C["output_field_checks"] = {"status": "PASS" if re.search(r'^OK$', t, re.M) else "FAIL", "functions": len(cases), "cases": sum(cases.values()),
    "source": rel(f'{H}/field_checks/field_checks_v7.0.0.txt')}
p = open(f'{H}/pytest/pytest_v7.0.0.txt').read(); m = re.search(r'(\d+) passed(?:, (\d+) failed)?', p)
C["pytest"] = {"status": "PASS" if m and not m.group(2) and 'failed' not in p.splitlines()[-1] else "FAIL", "passed": int(m.group(1)),
    "failed": int(m.group(2) or 0), "includes_new_release_tests": "test_release_v700.py" in p, "source": rel(f'{H}/pytest/pytest_v7.0.0.txt')}
bi = []
for f in sorted(glob.glob(f'{H}/browser/builtin_*/*.json')):
    for e in json.load(open(f)):
        if not e.get('available'): bi.append({"build": os.path.basename(f), "engine": e['engine'], "status": "NOT RUN", "reason": e.get('reason', '')[:120]}); continue
        for r in e['runs']: bi.append({"build": os.path.basename(f), "engine": e['engine'] + ' ' + e.get('version', ''), "mode": r['mode'], "passed": r['passed'], "total": r['total'], "errors": len(r.get('errors', [])),
                                       "status": "PASS" if r['passed'] == r['total'] == 257 and not r.get('errors') else "FAIL"})
C["builtin_suite_257"] = {"runs": bi}
sm = []
for f in sorted(glob.glob(f'{H}/browser/smoke_*/*.json')):
    for e in json.load(open(f)):
        if e.get('available') is False: sm.append({"build": os.path.basename(f), "engine": e['engine'], "status": "NOT RUN"}); continue
        for r in e['runs']: sm.append({"build": os.path.basename(f), "engine": e['engine'], "mode": r['mode'], "viewport": r['viewport'], "tabs": f"{r['tabs_visible']}/{r['tabs_total']}",
                                       "errors": len(r['errors']), "overflowing_tabs": len(r['tabs_overflowing']), "csv_export_ok": r['export_ok'],
                                       "status": "PASS" if r['tabs_visible'] == r['tabs_total'] == 44 and not r['errors'] and r['export_ok'] and not r['tabs_overflowing'] else "FAIL"})
C["ui_smoke_44_tabs"] = {"runs": sm}
rc = []
for f in sorted(glob.glob(f'{H}/regressions/release_checks_*.json')):
    d = json.load(open(f)); rc.append({"file": os.path.basename(f), "browser": d['browser'], "mode": d['mode'], "passed": d['summary']['passed'], "total": d['summary']['total'],
                                       "status": "PASS" if d['summary']['passed'] == d['summary']['total'] else "FAIL"})
C["release_checks_browser"] = {"covers": "displayed version, English-mode regressions, Pell table, i18n (uk+en), M-5, built-in suite in uk and en, CSV bytes, project JSON round trip", "runs": rc}
b = open(f'{H}/build/build_reproducibility.txt').read()
C["build_reproducibility"] = {"status": "PASS" if 'RESULT: byte-identical' in b and 'changes files: 0' in b else "FAIL", "source": rel(f'{H}/build/build_reproducibility.txt')}
sw = {k: json.load(open(f'{H}/build/sw_update_6.0_to_{k}.json'))['newVersionShownAfterReloads'] for k in ('7.0.0_final', '7.0.0-app_with_rc1_sw')}
C["service_worker_update_6.0_to_7.0.0"] = {"status": "PASS" if all(sw['7.0.0_final']) and not any(sw['7.0.0-app_with_rc1_sw']) else "FAIL",
    "new_version_shown": sw, "note": "localhost http server; update check triggered explicitly (registration.update())"}
i = json.load(open(f'{H}/i18n/i18n_scan_en_v7.0.0.json'))
left = {k: (v['open'] + v['afterRun']) for k, v in i.items() if not v.get('timeout') and (v['open'] + v['afterRun'])}
C["i18n_english_scan_44_tabs"] = {"tabs_with_cyrillic": sorted(left), "timeouts": [k for k, v in i.items() if v.get('timeout')],
    "note": "remaining items are sample input data (rsa, pqc), the Ukrainian-alphabet cipher demonstration (classic) and bilingual labels (nb, sci, pub); built-in test names (Automatic tests tab) are not translated",
    "source": rel(f'{H}/i18n/i18n_scan_en_v7.0.0.json')}
C["not_run"] = {"firefox": "NOT RUN (browser binary not installed; downloads blocked)", "webkit": "NOT RUN (binary not installed)", "safari": "NOT RUN (no macOS/iOS)",
    "msedge": "NOT RUN", "internet_connected_online_mode": "NOT RUN (environment has no internet; 'online' runs had network enabled but no reachable hosts)",
    "external_comparison_sympy_pari_sage": "NOT RUN (no network; harness unchanged)", "lean_machine_check": "NOT RUN (toolchain download blocked)",
    "netlify_deployment": "NOT RUN (no deployment performed)", "independent_reproduction_other_machine": "NOT RUN"}
json.dump(R, open(f'{H}/FINAL_TEST_RESULTS.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: (v.get('status') if isinstance(v, dict) and 'status' in v else '') for k, v in C.items()}, indent=0))

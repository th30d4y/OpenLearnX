"""Scoring for coding exam submissions."""
import time

from services.real_compiler_service import real_compiler_service


def calculate_dynamic_score(code, language, problem):
    """Run `code` against the problem's test cases and return a score summary.

    Each test case may carry a `points` value; cases without one share the
    remaining points of `total_points` (default 100) equally. Test input is
    sent on stdin and trimmed stdout is compared with `expected_output`.
    """
    test_cases = [tc for tc in (problem.get('test_cases') or []) if isinstance(tc, dict)]
    total_points = problem.get('total_points', 100) or 100
    started = time.time()

    if not test_cases:
        return {
            'score': 0, 'passed_tests': 0, 'total_tests': 0, 'test_results': [],
            'execution_time': 0,
            'details': {'points_earned': 0, 'total_points': total_points},
        }

    fixed = sum(tc.get('points', 0) for tc in test_cases if 'points' in tc)
    unscored = [tc for tc in test_cases if 'points' not in tc]
    default_points = max(total_points - fixed, 0) / len(unscored) if unscored else 0

    results, earned, passed = [], 0, 0
    for tc in test_cases:
        points = tc.get('points', default_points)
        run = real_compiler_service.execute_code(
            code=code, language=language, input_data=str(tc.get('input', ''))
        )
        output = (run.get('output') or '').strip() if run.get('success') else ''
        ok = bool(run.get('success')) and output == str(tc.get('expected_output', '')).strip()
        if ok:
            passed += 1
            earned += points
        results.append({
            'passed': ok,
            'description': tc.get('description', ''),
            'points_earned': points if ok else 0,
            'error': '' if ok else (run.get('error') or 'Output did not match expected output'),
        })

    possible = fixed + default_points * len(unscored)
    score = round(earned / possible * 100) if possible else 0
    return {
        'score': score,
        'passed_tests': passed,
        'total_tests': len(test_cases),
        'test_results': results,
        'execution_time': round(time.time() - started, 3),
        'details': {'points_earned': round(earned), 'total_points': total_points},
    }

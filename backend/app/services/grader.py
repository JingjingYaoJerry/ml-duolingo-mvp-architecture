from __future__ import annotations

from typing import Any

from app.schemas.exercises import (
    GradeResult,
    McqAnswer,
    McqPayload,
    PythonCodeAnswer,
    PythonCodePayload,
)


def grade_mcq(payload: dict, answer: dict) -> GradeResult:
    p = McqPayload.model_validate(payload)
    a = McqAnswer.model_validate(answer)
    if a.selectedIndex >= len(p.choices):
        return GradeResult(correct=False, score=0.0, feedback="Invalid selection", meta={})
    ok = a.selectedIndex == p.correctIndex
    fb = p.explanation if ok else None
    if not ok and p.explanation:
        fb = f"Not quite. {p.explanation}"
    return GradeResult(
        correct=ok,
        score=1.0 if ok else 0.0,
        feedback=fb,
        meta={"correctIndex": p.correctIndex},
    )


def grade_python_code(payload: dict, answer: dict) -> GradeResult:
    p = PythonCodePayload.model_validate(payload)
    a = PythonCodeAnswer.model_validate(answer)
    timeout = p.testHarness.timeoutSeconds
    assertions = [t.assertion for t in p.testHarness.hiddenTests]
    from app.services.sandbox import run_python_tests

    ok, msg, meta = run_python_tests(a.code, assertions, timeout)
    return GradeResult(
        correct=ok,
        score=1.0 if ok else 0.0,
        feedback=msg if not ok else "Nice work.",
        meta=meta,
    )


GRADERS: dict[str, Any] = {
    "mcq": grade_mcq,
    "python_code": grade_python_code,
}


def grade(exercise_type: str, payload: dict, answer: dict) -> GradeResult:
    fn = GRADERS.get(exercise_type)
    if not fn:
        raise ValueError(f"No grader for {exercise_type}")
    return fn(payload, answer)

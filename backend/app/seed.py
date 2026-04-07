"""Load demo curriculum. Run after migrations: python -m app.seed from backend directory."""

from sqlalchemy import insert
from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import SessionLocal
from app.models import Path, Unit, Lesson, LessonStep, Skill, skill_prerequisites


def run() -> None:
    db = SessionLocal()
    try:
        _seed(db)
        db.commit()
        print("Seed complete.")
    finally:
        db.close()


def _seed(db: Session) -> None:
    if db.query(Path).filter(Path.slug == "ml-foundations").first():
        print("Already seeded.")
        return

    s_loss = Skill(slug="cross-entropy", title="Cross-entropy", description="Classification loss")
    s_py = Skill(slug="python-basics", title="Python basics", description="Functions and return values")
    db.add_all([s_loss, s_py])
    db.flush()

    path = Path(slug="ml-foundations", title="ML Foundations")
    db.add(path)
    db.flush()

    unit = Unit(path_id=path.id, order_index=0, title="Getting started")
    db.add(unit)
    db.flush()

    lesson = Lesson(unit_id=unit.id, order_index=0, slug="intro-loss", title="Loss in classification")
    db.add(lesson)
    db.flush()

    step1 = LessonStep(
        lesson_id=lesson.id,
        order_index=0,
        exercise_type="mcq",
        content_version=settings.content_version,
        payload={
            "type": "mcq",
            "prompt": "For binary classification with probabilistic outputs, which loss is most standard?",
            "choices": ["Mean squared error", "Binary cross-entropy", "Hinge loss only", "L1 loss"],
            "correctIndex": 1,
            "explanation": "Cross-entropy compares predicted probabilities to true labels.",
        },
    )
    step2 = LessonStep(
        lesson_id=lesson.id,
        order_index=1,
        exercise_type="python_code",
        content_version=settings.content_version,
        payload={
            "type": "python_code",
            "prompt": "Implement `sigmoid(x)` using `math.exp`.",
            "starterCode": "import math\n\ndef sigmoid(x):\n    ...\n",
            "testHarness": {
                "hiddenTests": [
                    {"name": "mid", "assertion": "abs(sigmoid(0) - 0.5) < 1e-6"},
                    {"name": "pos", "assertion": "sigmoid(10) > 0.99"},
                ],
                "timeoutSeconds": 5,
            },
        },
    )
    db.add_all([step1, step2])
    db.flush()

    step1.skills.append(s_loss)
    step2.skills.extend([s_py, s_loss])

    db.execute(
        insert(skill_prerequisites).values(skill_id=s_loss.id, prerequisite_skill_id=s_py.id)
    )


if __name__ == "__main__":
    run()

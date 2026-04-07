import { useEffect, useState } from "react";
import * as api from "./api";

type Step = {
  id: number;
  order_index: number;
  exercise_type: string;
  payload: Record<string, unknown>;
};

type Lesson = {
  id: number;
  title: string;
  steps: Step[];
};

type Props = {
  pathTitle: string;
  lesson: Lesson;
  onLessonChange: (id: number) => void;
  allLessonIds: number[];
};

export default function LessonPlayer({ pathTitle, lesson, onLessonChange, allLessonIds }: Props) {
  const [idx, setIdx] = useState(0);
  const [stats, setStats] = useState<{ total_xp: number; current_streak: number } | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [lastResult, setLastResult] = useState<{ correct: boolean; lesson_completed: boolean } | null>(null);
  const [startedAt, setStartedAt] = useState<number>(() => Date.now());

  const step = lesson.steps[idx];
  const total = lesson.steps.length;

  useEffect(() => {
    setIdx(0);
    setFeedback(null);
    setLastResult(null);
    setStartedAt(Date.now());
  }, [lesson.id]);

  useEffect(() => {
    setStartedAt(Date.now());
    setFeedback(null);
    setLastResult(null);
  }, [step?.id]);

  useEffect(() => {
    api.getStats().then(setStats).catch(() => {});
  }, [lastResult]);

  async function onSubmitMcq(selectedIndex: number) {
    if (!step) return;
    const res = await api.submitStep(step.id, { selectedIndex }, startedAt);
    setFeedback(res.feedback ?? (res.correct ? "Correct!" : "Try again."));
    setLastResult({ correct: res.correct, lesson_completed: res.lesson_completed });
  }

  async function onSubmitCode(code: string) {
    if (!step) return;
    const res = await api.submitStep(step.id, { code }, startedAt);
    setFeedback(res.feedback ?? (res.correct ? "Correct!" : "Not quite."));
    setLastResult({ correct: res.correct, lesson_completed: res.lesson_completed });
  }

  if (!step) {
    return <p className="muted">No steps in this lesson.</p>;
  }

  return (
    <div className="player">
      <div className="toolbar">
        <div>
          <div className="eyebrow">{pathTitle}</div>
          <h2>{lesson.title}</h2>
        </div>
        {stats && (
          <div className="stats">
            <span>XP {stats.total_xp}</span>
            <span>Streak {stats.current_streak}</span>
          </div>
        )}
      </div>

      <div className="progress">
        Step {idx + 1} / {total}
      </div>

      {step.exercise_type === "mcq" && (
        <McqView
          key={step.id}
          payload={step.payload as McqPayload}
          onSubmit={onSubmitMcq}
        />
      )}
      {step.exercise_type === "python_code" && (
        <CodeView
          key={step.id}
          payload={step.payload as CodePayload}
          onSubmit={onSubmitCode}
        />
      )}

      {feedback && (
        <div className={`banner ${lastResult?.correct ? "ok" : "warn"}`}>
          {feedback}
        </div>
      )}

      <div className="nav">
        <button type="button" disabled={idx === 0} onClick={() => setIdx((i) => Math.max(0, i - 1))}>
          Back
        </button>
        <button
          type="button"
          disabled={idx >= total - 1}
          onClick={() => setIdx((i) => Math.min(total - 1, i + 1))}
        >
          Next
        </button>
      </div>

      <div className="lesson-picker">
        <span className="muted">Lesson</span>
        <select
          value={lesson.id}
          onChange={(e) => onLessonChange(Number(e.target.value))}
        >
          {allLessonIds.map((id) => (
            <option key={id} value={id}>
              #{id}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}

type McqPayload = {
  prompt: string;
  choices: string[];
};

function McqView({
  payload,
  onSubmit,
}: {
  payload: McqPayload;
  onSubmit: (i: number) => void;
}) {
  const [sel, setSel] = useState<number | null>(null);
  return (
    <section className="card exercise">
      <p className="prompt">{payload.prompt}</p>
      <ul className="choices">
        {payload.choices.map((c, i) => (
          <li key={i}>
            <label>
              <input
                type="radio"
                name="mcq"
                checked={sel === i}
                onChange={() => setSel(i)}
              />
              {c}
            </label>
          </li>
        ))}
      </ul>
      <button type="button" disabled={sel === null} onClick={() => sel !== null && onSubmit(sel)}>
        Check
      </button>
    </section>
  );
}

type CodePayload = {
  prompt: string;
  starterCode?: string;
};

function CodeView({
  payload,
  onSubmit,
}: {
  payload: CodePayload;
  onSubmit: (code: string) => void;
}) {
  const [code, setCode] = useState(payload.starterCode ?? "");
  return (
    <section className="card exercise">
      <p className="prompt">{payload.prompt}</p>
      <textarea
        className="code"
        value={code}
        onChange={(e) => setCode(e.target.value)}
        rows={12}
        spellCheck={false}
      />
      <button type="button" onClick={() => onSubmit(code)}>
        Run tests
      </button>
    </section>
  );
}

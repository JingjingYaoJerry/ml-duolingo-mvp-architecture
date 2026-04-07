import { useEffect, useMemo, useState } from "react";
import * as api from "./api";
import LessonPlayer from "./LessonPlayer";

type PathPayload = {
  id: number;
  slug: string;
  title: string;
  units: {
    id: number;
    lessons: { id: number; slug: string; title: string; steps: { id: number }[] }[];
  }[];
};

export default function App() {
  const [email, setEmail] = useState("demo@example.com");
  const [password, setPassword] = useState("demo12345");
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("token"));
  const [path, setPath] = useState<PathPayload | null>(null);
  const [lessonId, setLessonId] = useState<number | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const authed = !!token;

  useEffect(() => {
    if (token) localStorage.setItem("token", token);
    else localStorage.removeItem("token");
  }, [token]);

  useEffect(() => {
    if (!token) return;
    (async () => {
      try {
        setErr(null);
        const p = (await api.getPath("ml-foundations")) as PathPayload;
        setPath(p);
        const first = p.units[0]?.lessons[0];
        setLessonId(first?.id ?? null);
      } catch (e) {
        setErr(e instanceof Error ? e.message : "Failed to load path");
      }
    })();
  }, [token]);

  const lesson = useMemo(() => {
    if (!path || !lessonId) return null;
    for (const u of path.units) {
      for (const l of u.lessons) {
        if (l.id === lessonId) return l;
      }
    }
    return null;
  }, [path, lessonId]);

  async function handleRegister() {
    setErr(null);
    try {
      const { access_token } = await api.register(email, password);
      setToken(access_token);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Error");
    }
  }

  async function handleLogin() {
    setErr(null);
    try {
      const { access_token } = await api.login(email, password);
      setToken(access_token);
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Error");
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h1>ML Path</h1>
        {authed && (
          <button type="button" className="link" onClick={() => setToken(null)}>
            Sign out
          </button>
        )}
      </header>

      {!authed && (
        <section className="card">
          <h2>Welcome</h2>
          <p className="muted">Create an account or sign in to start the demo lesson.</p>
          <label>
            Email
            <input value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
            />
          </label>
          <div className="row">
            <button type="button" onClick={handleRegister}>
              Register
            </button>
            <button type="button" className="secondary" onClick={handleLogin}>
              Log in
            </button>
          </div>
          {err && <p className="error">{err}</p>}
        </section>
      )}

      {authed && path && lesson && (
        <LessonPlayer
          pathTitle={path.title}
          lesson={lesson}
          onLessonChange={setLessonId}
          allLessonIds={path.units.flatMap((u) => u.lessons.map((l) => l.id))}
        />
      )}

      {authed && err && <p className="error">{err}</p>}
    </div>
  );
}

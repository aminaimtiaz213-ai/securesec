import { useEffect, useState } from 'react';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { awareness } from '../api';

export default function AwarenessPage() {
  const [tips, setTips] = useState([]);
  const [quizzes, setQuizzes] = useState([]);
  const [activeQuiz, setActiveQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);

  useEffect(() => {
    awareness.tips().then((r) => setTips(r.data.tips));
    awareness.quizzes().then((r) => setQuizzes(r.data));
  }, []);

  const startQuiz = async (id) => {
    const r = await awareness.getQuiz(id);
    setActiveQuiz(r.data);
    setAnswers({});
    setResult(null);
  };

  const submit = async () => {
    const r = await awareness.submit(activeQuiz.id, answers);
    setResult(r.data);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Security Awareness Training"
        subtitle="Build safer habits with tips, quizzes, and progress tracking"
      />

      <GlassCard title="Daily security reminders">
        <ul className="space-y-2">
          {tips.map((t, i) => (
            <li key={i} className="list-row !mb-0 text-sm text-text-primary">{t}</li>
          ))}
        </ul>
      </GlassCard>

      <GlassCard title="Available assessments">
        {quizzes.map((q) => (
          <button
            key={q.id}
            onClick={() => startQuiz(q.id)}
            className="list-row w-full text-left hover:border-accent-violet/30 transition cursor-pointer !mb-2"
          >
            <span className="font-medium text-text-primary">{q.title}</span>
            <span className="text-accent-violet text-sm">Start →</span>
          </button>
        ))}
      </GlassCard>

      {activeQuiz && (
        <GlassCard title={activeQuiz.title} glow>
          {activeQuiz.questions.map((q) => (
            <div key={q.id} className="mb-5 pb-4 border-b border-white/6 last:border-0">
              <p className="font-medium text-sm text-text-primary mb-3">{q.question}</p>
              {q.options.map((o) => (
                <label key={o} className="flex items-center gap-2 text-sm text-text-muted mb-2 cursor-pointer hover:text-text-primary">
                  <input
                    type="radio"
                    name={`q${q.id}`}
                    value={o}
                    checked={answers[q.id] === o}
                    onChange={() => setAnswers({ ...answers, [q.id]: o })}
                    className="accent-accent-violet"
                  />
                  {o}
                </label>
              ))}
            </div>
          ))}
          <button onClick={submit} className="btn-primary">Submit answers</button>
          {result && (
            <p className="mt-4 text-accent-emerald font-semibold">
              Score: {result.score}/{result.total} ({result.percentage}%)
            </p>
          )}
        </GlassCard>
      )}
    </div>
  );
}

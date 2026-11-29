import { useState } from 'react';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { phishing } from '../api';

const levelStyle = {
  Safe: 'text-accent-emerald',
  Suspicious: 'text-accent-amber',
  'High Risk': 'text-accent-red',
};

const levelBadge = {
  Safe: 'badge-safe',
  Suspicious: 'badge-warning',
  'High Risk': 'badge-danger',
};

export default function PhishingPage() {
  const [type, setType] = useState('url');
  const [content, setContent] = useState('');
  const [result, setResult] = useState(null);

  const analyze = async (e) => {
    e.preventDefault();
    const r = await phishing.analyze(type, content);
    setResult(r.data);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Phishing Threat Analyzer"
        subtitle="Scan URLs and email content for suspicious patterns and risk indicators"
      />

      <GlassCard title="Submit content for analysis" glow>
        <form onSubmit={analyze} className="space-y-4">
          <select className="input-glass" value={type} onChange={(e) => setType(e.target.value)}>
            <option value="url">Suspicious URL</option>
            <option value="email">Email message body</option>
          </select>
          <textarea
            className="input-glass h-36 resize-none"
            placeholder="Paste a link or email text to evaluate…"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            required
          />
          <button type="submit" className="btn-primary">Run threat scan</button>
        </form>
      </GlassCard>

      {result && (
        <GlassCard title="Analysis report">
          <div className="flex items-center gap-3 mb-4">
            <span className={`text-2xl font-bold ${levelStyle[result.risk_level]}`}>
              {result.risk_level}
            </span>
            <span className={levelBadge[result.risk_level]}>{result.risk_score}/100 risk</span>
          </div>
          <ul className="space-y-2 text-sm text-text-muted">
            {result.findings.map((f, i) => (
              <li key={i} className="list-row !mb-0 text-text-primary">{f}</li>
            ))}
          </ul>
        </GlassCard>
      )}
    </div>
  );
}

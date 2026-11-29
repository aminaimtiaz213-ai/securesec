import { useEffect, useState } from 'react';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { analytics } from '../api';

export default function AnalyticsPage() {
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    analytics.loginLogs().then((r) => setLogs(r.data)).catch(() => setLogs([]));
  }, []);

  return (
    <div className="space-y-6">
      <PageHeader
        title="User Behavior Analytics"
        subtitle="Monitor authentication patterns, failed logins, and anomaly risk scores"
      />

      <GlassCard title="Authentication event log">
        {logs.map((l) => (
          <div key={l.id} className="list-row">
            <div>
              <p className="font-medium text-text-primary">{l.email}</p>
              <p className="text-xs text-text-muted mt-1">
                {l.ip_address || 'Unknown IP'} · {l.success ? (
                  <span className="text-accent-emerald">Successful</span>
                ) : (
                  <span className="text-accent-red">Failed</span>
                )}
              </p>
            </div>
            <div className="text-right">
              <p className={`font-bold text-sm ${l.risk_score > 50 ? 'text-accent-red' : 'text-accent-emerald'}`}>
                Risk {l.risk_score}
              </p>
              {l.risk_flags && <p className="text-xs text-text-muted max-w-[140px]">{l.risk_flags}</p>}
            </div>
          </div>
        ))}
        {!logs.length && <p className="text-text-muted text-sm">No login events yet. Admin or Analyst role required.</p>}
      </GlassCard>
    </div>
  );
}

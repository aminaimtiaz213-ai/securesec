import { useEffect, useState } from 'react';
import { Chart as ChartJS, ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js';
import { Bar, Doughnut } from 'react-chartjs-2';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { dashboard } from '../api';
import { chartDefaults, COLORS } from '../utils/chartTheme';

ChartJS.register(ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend);

export default function DashboardPage() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    dashboard.stats().then((r) => setStats(r.data)).catch(console.error);
    const t = setInterval(() => dashboard.stats().then((r) => setStats(r.data)), 10000);
    return () => clearInterval(t);
  }, []);

  if (!stats) {
    return (
      <div className="flex items-center justify-center h-64 text-text-muted">
        Loading security metrics…
      </div>
    );
  }

  const cards = [
    { label: 'Total Users', value: stats.total_users, accent: 'text-accent-violet' },
    { label: 'Stored Passwords', value: stats.total_passwords, accent: 'text-text-primary' },
    { label: 'Encrypted Files', value: stats.total_encrypted_files, accent: 'text-accent-emerald' },
    { label: 'Weak Passwords', value: stats.weak_passwords, accent: 'text-accent-amber' },
    { label: 'Security Score', value: stats.security_score, accent: 'text-accent-emerald' },
    { label: 'Phishing Scans', value: stats.phishing_attempts, accent: 'text-accent-violet' },
    { label: 'Active Sessions', value: stats.active_sessions, accent: 'text-text-primary' },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Security Operations Dashboard"
        subtitle="Real-time overview of platform activity, credential health, and threat detection"
      />

      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-4">
        {cards.map((c) => (
          <GlassCard key={c.label} className="text-center !p-4">
            <div className={`text-3xl font-bold ${c.accent}`}>{c.value}</div>
            <div className="text-xs text-text-muted mt-2">{c.label}</div>
          </GlassCard>
        ))}
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <GlassCard title="Weekly login activity">
          <Bar
            data={{
              labels: stats.weekly_activity.map((d) => d.day),
              datasets: [{
                label: 'Authentication events',
                data: stats.weekly_activity.map((d) => d.count),
                backgroundColor: COLORS.violet,
                borderRadius: 8,
              }],
            }}
            options={{ ...chartDefaults, plugins: { legend: { display: false } } }}
          />
        </GlassCard>

        <GlassCard title="Password strength distribution">
          <Doughnut
            data={{
              labels: stats.password_health.map((p) => p.label),
              datasets: [{
                data: stats.password_health.map((p) => p.count),
                backgroundColor: [COLORS.emerald, COLORS.amber, COLORS.red],
                borderWidth: 0,
              }],
            }}
            options={{ plugins: { legend: { labels: { color: '#94A3B8' } } } }}
          />
        </GlassCard>

        <GlassCard title="Encrypted file types">
          <Bar
            data={{
              labels: stats.file_encryption_stats.map((f) => f.type) || ['—'],
              datasets: [{
                label: 'Files',
                data: stats.file_encryption_stats.map((f) => f.count) || [0],
                backgroundColor: COLORS.emerald,
                borderRadius: 8,
              }],
            }}
            options={{ ...chartDefaults, plugins: { legend: { display: false } } }}
          />
        </GlassCard>

        <GlassCard title="Phishing risk breakdown">
          <Doughnut
            data={{
              labels: stats.threat_detection_stats.map((t) => t.level),
              datasets: [{
                data: stats.threat_detection_stats.map((t) => t.count),
                backgroundColor: [COLORS.emerald, COLORS.amber, COLORS.red],
                borderWidth: 0,
              }],
            }}
            options={{ plugins: { legend: { labels: { color: '#94A3B8' } } } }}
          />
        </GlassCard>
      </div>
    </div>
  );
}

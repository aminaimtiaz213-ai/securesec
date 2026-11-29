import { useEffect, useState } from 'react';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { audit } from '../api';

export default function AuditPage() {
  const [logs, setLogs] = useState([]);
  const [search, setSearch] = useState('');

  useEffect(() => {
    audit.logs({ q: search || undefined }).then((r) => setLogs(r.data)).catch(() => setLogs([]));
  }, [search]);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Audit & Compliance Logs"
        subtitle="Searchable record of user actions, vault access, and administrative events"
      />

      <GlassCard>
        <input
          className="input-glass mb-4"
          placeholder="Filter by keyword…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left border-b border-white/10 text-text-muted">
                <th className="p-3 font-medium">Timestamp</th>
                <th className="p-3 font-medium">Action</th>
                <th className="p-3 font-medium">Resource</th>
                <th className="p-3 font-medium">IP</th>
                <th className="p-3 font-medium">Details</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((l) => (
                <tr key={l.id} className="border-b border-white/5 hover:bg-white/3">
                  <td className="p-3 text-xs text-text-muted">{new Date(l.created_at).toLocaleString()}</td>
                  <td className="p-3 text-accent-violet">{l.action}</td>
                  <td className="p-3 text-text-primary">{l.resource_type}</td>
                  <td className="p-3 text-text-muted">{l.ip_address || '—'}</td>
                  <td className="p-3 text-xs text-text-muted truncate max-w-[180px]">{l.details || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {!logs.length && <p className="text-text-muted text-sm p-4">No audit entries found.</p>}
        </div>
      </GlassCard>
    </div>
  );
}

import { useEffect, useState } from 'react';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { incidents } from '../api';

const sevBadge = {
  Low: 'badge-safe',
  Medium: 'badge-warning',
  High: 'badge-warning',
  Critical: 'badge-danger',
};

export default function IncidentsPage() {
  const [list, setList] = useState([]);
  const [form, setForm] = useState({ title: '', description: '', severity: 'Medium' });

  const load = () => incidents.list().then((r) => setList(r.data));
  useEffect(() => { load(); }, []);

  const create = async (e) => {
    e.preventDefault();
    await incidents.create(form);
    setForm({ title: '', description: '', severity: 'Medium' });
    load();
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Incident Response Center"
        subtitle="Log security events, assign severity, and track resolution status"
      />

      <GlassCard title="Report new incident">
        <form onSubmit={create} className="space-y-4">
          <input className="input-glass" placeholder="Incident title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
          <textarea className="input-glass h-28 resize-none" placeholder="Describe what happened…" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} required />
          <select className="input-glass" value={form.severity} onChange={(e) => setForm({ ...form, severity: e.target.value })}>
            {['Low', 'Medium', 'High', 'Critical'].map((s) => <option key={s}>{s}</option>)}
          </select>
          <button type="submit" className="btn-primary">Submit incident</button>
        </form>
      </GlassCard>

      <GlassCard title="Active & historical incidents">
        {list.map((i) => (
          <div key={i.id} className="list-row flex-col !items-start gap-2">
            <div className="flex justify-between w-full items-start">
              <h3 className="font-semibold text-text-primary">{i.title}</h3>
              <span className={sevBadge[i.severity]}>{i.severity}</span>
            </div>
            <p className="text-sm text-text-muted">{i.description}</p>
            <p className="text-xs text-accent-emerald">Status: {i.status}</p>
          </div>
        ))}
        {!list.length && <p className="text-text-muted text-sm">No incidents recorded.</p>}
      </GlassCard>
    </div>
  );
}

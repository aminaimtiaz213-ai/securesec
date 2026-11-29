import { useEffect, useState } from 'react';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { passwords } from '../api';

const strengthBadge = {
  Strong: 'badge-safe',
  Medium: 'badge-warning',
  Weak: 'badge-danger',
};

export default function PasswordVaultPage() {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState({ title: '', username: '', password: '', category: 'General', url: '' });
  const [search, setSearch] = useState('');

  const load = () => passwords.list({ q: search || undefined }).then((r) => setItems(r.data));
  useEffect(() => { load(); }, [search]);

  const handleCreate = async (e) => {
    e.preventDefault();
    await passwords.create(form);
    setForm({ title: '', username: '', password: '', category: 'General', url: '' });
    load();
  };

  const handleGenerate = async () => {
    const r = await passwords.generate(16);
    setForm((f) => ({ ...f, password: r.data.password }));
  };

  const handleReveal = async (id) => {
    const r = await passwords.reveal(id);
    alert(`Decrypted password: ${r.data.password}`);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Encrypted Password Vault"
        subtitle="Store credentials with AES-256 encryption and strength analysis"
      />

      <GlassCard title="Add new credential">
        <form onSubmit={handleCreate} className="grid md:grid-cols-2 gap-3">
          <input className="input-glass" placeholder="Service name" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
          <input className="input-glass" placeholder="Username / email" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
          <input className="input-glass" placeholder="Password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
          <input className="input-glass" placeholder="Category" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} />
          <input className="input-glass md:col-span-2" placeholder="Website URL (optional)" value={form.url} onChange={(e) => setForm({ ...form, url: e.target.value })} />
          <div className="flex gap-2 md:col-span-2">
            <button type="button" onClick={handleGenerate} className="btn-secondary">Generate secure password</button>
            <button type="submit" className="btn-primary">Encrypt & save</button>
          </div>
        </form>
      </GlassCard>

      <GlassCard title="Your vault">
        <input className="input-glass mb-4" placeholder="Search credentials…" value={search} onChange={(e) => setSearch(e.target.value)} />
        <div className="space-y-2">
          {items.map((p) => (
            <div key={p.id} className="list-row">
              <div>
                <p className="font-medium text-text-primary">{p.title}</p>
                <p className="text-xs text-text-muted mt-1">
                  {p.category}
                  {p.strength_label && (
                    <span className={`ml-2 ${strengthBadge[p.strength_label] || ''}`}>
                      {p.strength_label} ({p.strength_score})
                    </span>
                  )}
                </p>
              </div>
              <div className="flex gap-2">
                <button onClick={() => handleReveal(p.id)} className="btn-secondary text-sm py-2">Reveal</button>
                <button onClick={() => passwords.delete(p.id).then(load)} className="btn-danger text-sm">Delete</button>
              </div>
            </div>
          ))}
          {!items.length && <p className="text-text-muted text-sm">No credentials stored yet.</p>}
        </div>
      </GlassCard>
    </div>
  );
}

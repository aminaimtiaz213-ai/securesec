import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const links = [
  { to: '/', label: 'Dashboard', icon: '◈' },
  { to: '/passwords', label: 'Password Vault', icon: '⬡' },
  { to: '/files', label: 'File Vault', icon: '▣' },
  { to: '/chat', label: 'Security AI', icon: '◎' },
  { to: '/phishing', label: 'Phishing Scan', icon: '⚠' },
  { to: '/incidents', label: 'Incidents', icon: '!' },
  { to: '/awareness', label: 'Awareness', icon: '✦' },
  { to: '/audit', label: 'Audit Logs', icon: '☰' },
  { to: '/analytics', label: 'Analytics', icon: '↗' },
];

export default function Sidebar() {
  const { user, logout } = useAuth();

  return (
    <aside className="glass-sidebar w-64 min-h-screen p-5 flex flex-col relative z-10">
      <div className="mb-8 px-2">
        <div className="flex items-center gap-2">
          <div className="w-9 h-9 rounded-xl bg-accent-violet/20 border border-accent-violet/40 flex items-center justify-center text-accent-violet font-bold text-sm">
            CS
          </div>
          <div>
            <h1 className="text-base font-bold text-text-primary">CyberSec</h1>
            <p className="text-xs text-text-muted">Management Platform</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 space-y-1">
        {links.map((l) => (
          <NavLink
            key={l.to}
            to={l.to}
            end={l.to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm transition ${
                isActive
                  ? 'nav-active font-medium text-text-primary'
                  : 'text-text-muted hover:text-text-primary hover:bg-white/5 border border-transparent'
              }`
            }
          >
            <span className="text-accent-violet w-5 text-center">{l.icon}</span>
            <span>{l.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="glass-card p-4 mt-4 !rounded-xl">
        <p className="text-sm font-medium text-text-primary truncate">{user?.full_name || user?.username}</p>
        <p className="text-xs text-text-muted truncate">{user?.email}</p>
        <p className="text-xs text-accent-emerald mt-1">{user?.roles?.join(' · ')}</p>
        <button onClick={logout} className="btn-danger w-full mt-3 text-sm py-2">
          Sign out
        </button>
      </div>
    </aside>
  );
}

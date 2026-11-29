import { useState } from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { auth } from '../api';

const steps = [
  { num: 1, title: 'Authenticate', desc: 'Sign in with your organization credentials' },
  { num: 2, title: 'Verify identity', desc: 'Complete MFA if enabled on your account' },
  { num: 3, title: 'Access console', desc: 'Open the security operations dashboard' },
];

function ShieldIcon() {
  return (
    <svg className="w-20 h-20 text-accent-violet mx-auto mb-4 drop-shadow-glow" viewBox="0 0 80 80" fill="none">
      <path
        d="M40 8L12 18v22c0 16 12 28 28 32 16-4 28-16 28-32V18L40 8z"
        stroke="currentColor"
        strokeWidth="2"
        fill="rgba(167,139,250,0.08)"
      />
      <circle cx="40" cy="38" r="10" stroke="#34D399" strokeWidth="2" fill="none" />
      <path d="M36 38l3 3 6-7" stroke="#34D399" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export default function LoginPage() {
  const { user, login } = useAuth();
  const [email, setEmail] = useState('admin@cybersec.com');
  const [password, setPassword] = useState('Admin@12345');
  const [mfa, setMfa] = useState('');
  const [mfaRequired, setMfaRequired] = useState(false);
  const [error, setError] = useState('');
  const [registerMode, setRegisterMode] = useState(false);
  const [username, setUsername] = useState('');
  const activeStep = mfaRequired ? 2 : registerMode ? 1 : 1;

  if (user) return <Navigate to="/" />;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      if (registerMode) {
        await auth.register({ email, username, password, full_name: username });
        const res = await login(email, password);
        if (res?.mfa_required) setMfaRequired(true);
      } else {
        const res = await login(email, password, mfa || undefined);
        if (res?.mfa_required) setMfaRequired(true);
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Authentication failed. Check your credentials.');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative">
      <div className="app-bg" />

      <div className="glass-card-glow w-full max-w-5xl overflow-hidden flex flex-col lg:flex-row relative z-10">
        {/* Left — onboarding panel (reference-inspired) */}
        <div className="auth-panel-gradient lg:w-[42%] p-8 lg:p-10 flex flex-col justify-between min-h-[320px]">
          <div>
            <p className="text-xs uppercase tracking-widest text-accent-violet font-semibold mb-3">
              Secure Operations Portal
            </p>
            <h1 className="text-2xl lg:text-3xl font-bold text-text-primary leading-tight mb-2">
              Centralized Cybersecurity Control
            </h1>
            <p className="text-sm text-text-muted leading-relaxed">
              Monitor threats, manage credentials, and protect assets from one unified console.
            </p>
          </div>

          <div className="space-y-3 mt-8">
            {steps.map((s) => (
              <div
                key={s.num}
                className={activeStep === s.num ? 'step-active' : 'step-inactive'}
              >
                <div
                  className={`step-num ${
                    activeStep === s.num
                      ? 'bg-[#0B0F1A] text-white'
                      : 'bg-white/10 text-text-muted border border-white/10'
                  }`}
                >
                  {s.num}
                </div>
                <div>
                  <p className={`text-sm font-semibold ${activeStep === s.num ? 'text-[#0B0F1A]' : 'text-text-primary'}`}>
                    {s.title}
                  </p>
                  <p className={`text-xs mt-0.5 ${activeStep === s.num ? 'text-gray-600' : 'text-text-muted'}`}>
                    {s.desc}
                  </p>
                </div>
              </div>
            ))}
          </div>

          <p className="text-xs text-text-muted mt-8 hidden lg:block">
            AES-256 vault · JWT sessions · Real-time threat analytics
          </p>
        </div>

        {/* Right — sign-in form */}
        <div className="flex-1 p-8 lg:p-10 flex flex-col justify-center">
          <div className="max-w-sm mx-auto w-full">
            <ShieldIcon />
            <h2 className="text-xl font-bold text-text-primary text-center mb-1">
              {registerMode ? 'Create your account' : 'Sign in to console'}
            </h2>
            <p className="text-sm text-text-muted text-center mb-8">
              {registerMode
                ? 'Register to access password vault, file encryption, and security tools.'
                : 'Enter your credentials to access the management platform.'}
            </p>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="text-xs text-text-muted mb-1.5 block">Work email</label>
                <input
                  className="input-glass"
                  type="email"
                  placeholder="you@organization.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                />
              </div>

              {registerMode && (
                <div>
                  <label className="text-xs text-text-muted mb-1.5 block">Username</label>
                  <input
                    className="input-glass"
                    placeholder="Choose a username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                  />
                </div>
              )}

              <div>
                <label className="text-xs text-text-muted mb-1.5 block">Password</label>
                <input
                  className="input-glass"
                  type="password"
                  placeholder="Minimum 8 characters"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>

              {mfaRequired && (
                <div>
                  <label className="text-xs text-accent-emerald mb-1.5 block">MFA verification code</label>
                  <input
                    className="input-glass border-accent-emerald/40 focus:ring-accent-emerald/30"
                    placeholder="6-digit authenticator code"
                    value={mfa}
                    onChange={(e) => setMfa(e.target.value)}
                  />
                </div>
              )}

              {error && (
                <p className="text-accent-red text-sm bg-accent-red/10 border border-accent-red/30 rounded-xl px-3 py-2">
                  {typeof error === 'string' ? error : 'Request failed'}
                </p>
              )}

              <button type="submit" className="btn-primary w-full">
                {registerMode ? 'Create account' : 'Sign in securely'}
              </button>
            </form>

            <button
              type="button"
              className="text-sm mt-6 w-full text-center text-text-muted hover:text-accent-violet transition"
              onClick={() => {
                setRegisterMode(!registerMode);
                setError('');
              }}
            >
              {registerMode ? 'Already registered? Sign in' : 'Need an account? Register here'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

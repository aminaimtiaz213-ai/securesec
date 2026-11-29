import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import Sidebar from './components/Sidebar';
import LoginPage from './pages/Login';
import DashboardPage from './pages/Dashboard';
import PasswordVaultPage from './pages/PasswordVault';
import FileVaultPage from './pages/FileVault';
import ChatPage from './pages/Chat';
import PhishingPage from './pages/Phishing';
import IncidentsPage from './pages/Incidents';
import AwarenessPage from './pages/Awareness';
import AuditPage from './pages/Audit';
import AnalyticsPage from './pages/Analytics';

function Layout({ children }) {
  return (
    <div className="flex min-h-screen relative">
      <div className="app-bg" />
      <Sidebar />
      <main className="flex-1 p-6 lg:p-8 overflow-auto relative z-10">{children}</main>
    </div>
  );
}

function PrivateRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center relative">
        <div className="app-bg" />
        <div className="glass-card px-8 py-6 text-text-muted relative z-10">Loading secure session…</div>
      </div>
    );
  }
  if (!user) return <Navigate to="/login" />;
  return <Layout>{children}</Layout>;
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<PrivateRoute><DashboardPage /></PrivateRoute>} />
          <Route path="/passwords" element={<PrivateRoute><PasswordVaultPage /></PrivateRoute>} />
          <Route path="/files" element={<PrivateRoute><FileVaultPage /></PrivateRoute>} />
          <Route path="/chat" element={<PrivateRoute><ChatPage /></PrivateRoute>} />
          <Route path="/phishing" element={<PrivateRoute><PhishingPage /></PrivateRoute>} />
          <Route path="/incidents" element={<PrivateRoute><IncidentsPage /></PrivateRoute>} />
          <Route path="/awareness" element={<PrivateRoute><AwarenessPage /></PrivateRoute>} />
          <Route path="/audit" element={<PrivateRoute><AuditPage /></PrivateRoute>} />
          <Route path="/analytics" element={<PrivateRoute><AnalyticsPage /></PrivateRoute>} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from '@/store/auth';
import ProtectedRoute from '@/components/ProtectedRoute/ProtectedRoute';
import Layout from '@/components/Layout/Layout';
import WebsiteLayout from '@/components/WebsiteLayout/WebsiteLayout';
import AdminLayout from '@/components/AdminLayout/AdminLayout';
import Login from '@/pages/Login/Login';
import Register from '@/pages/Register/Register';
import Home from '@/pages/Website/Home';
import Features from '@/pages/Website/Features';
import About from '@/pages/Website/About';
import Chat from '@/pages/Chat/Chat';
import Memories from '@/pages/Memories/Memories';
import Profile from '@/pages/Profile/Profile';
import Personality from '@/pages/Personality/Personality';
import Knowledge from '@/pages/Knowledge/Knowledge';
import Emotions from '@/pages/Emotions/Emotions';
import Growth from '@/pages/Growth/Growth';
import Ethics from '@/pages/Ethics/Ethics';
import DataImport from '@/pages/DataImport/DataImport';
import Onboarding from '@/pages/Onboarding/Onboarding';
import AdminLogin from '@/pages/AdminLogin/AdminLogin';
import Dashboard from '@/pages/AdminDashboard/Dashboard';
import Users from '@/pages/AdminDashboard/Users';
import SystemSettings from '@/pages/AdminDashboard/SystemSettings';
import AuditLogs from '@/pages/AdminDashboard/AuditLogs';
import '@/App.css';

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Website (public) */}
          <Route element={<WebsiteLayout />}>
            <Route path="/" element={<Home />} />
            <Route path="/features" element={<Features />} />
            <Route path="/about" element={<About />} />
          </Route>

          {/* App default entry -> login */}
          <Route path="/app" element={<Navigate to="/app/login" replace />} />

          {/* App auth (public) */}
          <Route path="/app/login" element={<Login />} />
          <Route path="/app/register" element={<Register />} />

          {/* App onboarding (protected) */}
          <Route
            path="/app/onboarding"
            element={
              <ProtectedRoute>
                <Onboarding />
              </ProtectedRoute>
            }
          />

          {/* App (protected) */}
          <Route
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            <Route path="/app/chat" element={<Chat />} />
            <Route path="/app/memories" element={<Memories />} />
            <Route path="/app/profile" element={<Profile />} />
            <Route path="/app/personality" element={<Personality />} />
            <Route path="/app/knowledge" element={<Knowledge />} />
            <Route path="/app/emotions" element={<Emotions />} />
            <Route path="/app/growth" element={<Growth />} />
            <Route path="/app/ethics" element={<Ethics />} />
            <Route path="/app/data" element={<DataImport />} />
          </Route>

          {/* Admin login (public) */}
          <Route path="/admin/login" element={<AdminLogin />} />

          {/* Admin (protected, admin role) */}
          <Route
            element={
              <ProtectedRoute requiredRole="admin">
                <AdminLayout />
              </ProtectedRoute>
            }
          >
            <Route path="/admin" element={<Dashboard />} />
            <Route path="/admin/users" element={<Users />} />
            <Route path="/admin/settings" element={<SystemSettings />} />
            <Route path="/admin/audit-logs" element={<AuditLogs />} />
          </Route>

          {/* Fallback */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

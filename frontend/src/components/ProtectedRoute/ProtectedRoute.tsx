import { Navigate } from 'react-router-dom';
import { useAuth } from '@/store/auth';
import type { ReactNode } from 'react';

interface Props {
  children: ReactNode;
  requiredRole?: 'admin';
}

export default function ProtectedRoute({ children, requiredRole }: Props) {
  const { isAuthenticated, token, user } = useAuth();

  if (!token) {
    const loginPath = requiredRole === 'admin' ? '/admin/login' : '/app/login';
    return <Navigate to={loginPath} replace />;
  }

  if (!isAuthenticated) {
    return <div className="loading-screen">加载中...</div>;
  }

  if (
    requiredRole === 'admin' &&
    user &&
    user.role !== 'admin' &&
    user.role !== 'super_admin'
  ) {
    return <Navigate to="/admin/login" replace />;
  }

  return <>{children}</>;
}

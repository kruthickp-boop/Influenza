import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import Navbar from './components/Navbar';
import ProtectedRoute from './components/ProtectedRoute';
import LoadingSpinner from './components/LoadingSpinner';

import Landing from './pages/Landing';
import Login from './pages/Login';
import Register from './pages/Register';
import InfluencerDashboard from './pages/InfluencerDashboard';
import CompanyDashboard from './pages/CompanyDashboard';
import AdminDashboard from './pages/AdminDashboard';
import InfluencerDiscovery from './pages/InfluencerDiscovery';
import InfluencerProfile from './pages/InfluencerProfile';
import CampaignCreate from './pages/CampaignCreate';
import CampaignList from './pages/CampaignList';
import CampaignDetail from './pages/CampaignDetail';
import SponsorshipRequests from './pages/SponsorshipRequests';
import SavedInfluencers from './pages/SavedInfluencers';
import Notifications from './pages/Notifications';
import Settings from './pages/Settings';
import Analytics from './pages/Analytics';
import NotFound from './pages/NotFound';

const DashboardRedirect: React.FC = () => {
  const { user, loading } = useAuth();
  if (loading) return <LoadingSpinner />;
  if (!user) return <Navigate to="/" replace />;
  switch (user.role) {
    case 'admin':
      return <Navigate to="/admin" replace />;
    case 'company':
      return <Navigate to="/company/dashboard" replace />;
    case 'influencer':
      return <Navigate to="/influencer/dashboard" replace />;
    default:
      return <Navigate to="/" replace />;
  }
};

const AppRoutes: React.FC = () => {
  const { isAuthenticated } = useAuth();

  return (
    <div className="min-h-screen bg-slate-50">
      {isAuthenticated && <Navbar />}
      <Routes>
        {/* Public Routes */}
        <Route path="/" element={isAuthenticated ? <DashboardRedirect /> : <Landing />} />
        <Route path="/login" element={isAuthenticated ? <DashboardRedirect /> : <Login />} />
        <Route path="/register" element={isAuthenticated ? <DashboardRedirect /> : <Register />} />

        {/* Dashboard redirect */}
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardRedirect />
            </ProtectedRoute>
          }
        />

        {/* Influencer Routes */}
        <Route
          path="/influencer/dashboard"
          element={
            <ProtectedRoute allowedRoles={['influencer']}>
              <InfluencerDashboard />
            </ProtectedRoute>
          }
        />

        {/* Company Routes */}
        <Route
          path="/company/dashboard"
          element={
            <ProtectedRoute allowedRoles={['company']}>
              <CompanyDashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/discover"
          element={
            <ProtectedRoute allowedRoles={['company']}>
              <InfluencerDiscovery />
            </ProtectedRoute>
          }
        />
        <Route
          path="/saved"
          element={
            <ProtectedRoute allowedRoles={['company']}>
              <SavedInfluencers />
            </ProtectedRoute>
          }
        />

        {/* Admin Routes */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute allowedRoles={['admin']}>
              <AdminDashboard />
            </ProtectedRoute>
          }
        />

        {/* Shared Routes */}
        <Route
          path="/influencers/:id"
          element={
            <ProtectedRoute>
              <InfluencerProfile />
            </ProtectedRoute>
          }
        />
        <Route
          path="/campaigns"
          element={
            <ProtectedRoute allowedRoles={['company', 'influencer']}>
              <CampaignList />
            </ProtectedRoute>
          }
        />
        <Route
          path="/campaigns/create"
          element={
            <ProtectedRoute allowedRoles={['company']}>
              <CampaignCreate />
            </ProtectedRoute>
          }
        />
        <Route
          path="/campaigns/:id"
          element={
            <ProtectedRoute allowedRoles={['company', 'influencer']}>
              <CampaignDetail />
            </ProtectedRoute>
          }
        />
        <Route
          path="/campaigns/:id/edit"
          element={
            <ProtectedRoute allowedRoles={['company']}>
              <CampaignCreate />
            </ProtectedRoute>
          }
        />
        <Route
          path="/sponsorship-requests"
          element={
            <ProtectedRoute allowedRoles={['company', 'influencer']}>
              <SponsorshipRequests />
            </ProtectedRoute>
          }
        />
        <Route
          path="/notifications"
          element={
            <ProtectedRoute>
              <Notifications />
            </ProtectedRoute>
          }
        />
        <Route
          path="/settings"
          element={
            <ProtectedRoute>
              <Settings />
            </ProtectedRoute>
          }
        />
        <Route
          path="/analytics"
          element={
            <ProtectedRoute>
              <Analytics />
            </ProtectedRoute>
          }
        />

        {/* 404 */}
        <Route path="*" element={<NotFound />} />
      </Routes>
    </div>
  );
};

const App: React.FC = () => {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
};

export default App;

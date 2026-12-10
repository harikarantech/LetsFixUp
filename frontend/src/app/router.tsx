import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { useAuthStore } from "../store/useAuthStore";
import { CitizenLayout } from "../layouts/CitizenLayout";
import { AuthorityLayout } from "../layouts/AuthorityLayout";
import { LandingPage } from "../features/citizen/LandingPage";
import { LoginPage } from "../features/authentication/LoginPage";
import { RegisterPage } from "../features/authentication/RegisterPage";
import { CitizenHomePage } from "../features/citizen/CitizenHomePage";
import { ReportIssuePage } from "../features/citizen/ReportIssuePage";
import { MyReportsPage } from "../features/citizen/MyReportsPage";
import { NearbyIssuesPage } from "../features/citizen/NearbyIssuesPage";
import { ReportDetailPage } from "../features/reports/ReportDetailPage";
import { AuthorityDashboardPage } from "../features/authority/AuthorityDashboardPage";
import { AuthorityCaseDetailPage } from "../features/authority/AuthorityCaseDetailPage";
import { AnalyticsDashboardPage } from "../features/analytics/AnalyticsDashboardPage";
import { AdminConsolePage } from "../features/admin/AdminConsolePage";
import { NotificationsPage } from "../features/notifications/NotificationsPage";

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const token = useAuthStore((s) => s.accessToken);
  return token ? <>{children}</> : <Navigate to="/login" replace />;
};

export const AppRouter: React.FC = () => (
  <BrowserRouter>
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      {/* Citizen PWA Surface */}
      <Route
        path="/citizen"
        element={
          <ProtectedRoute>
            <CitizenLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<CitizenHomePage />} />
        <Route path="report" element={<ReportIssuePage />} />
        <Route path="my-reports" element={<MyReportsPage />} />
        <Route path="nearby" element={<NearbyIssuesPage />} />
        <Route path="reports/:id" element={<ReportDetailPage />} />
        <Route path="notifications" element={<NotificationsPage />} />
      </Route>

      {/* Authority, Analytics & Admin Surfaces */}
      <Route
        element={
          <ProtectedRoute>
            <AuthorityLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/authority" element={<AuthorityDashboardPage />} />
        <Route path="/authority/cases/:id" element={<AuthorityCaseDetailPage />} />
        <Route path="/analytics" element={<AnalyticsDashboardPage />} />
        <Route path="/admin" element={<AdminConsolePage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  </BrowserRouter>
);

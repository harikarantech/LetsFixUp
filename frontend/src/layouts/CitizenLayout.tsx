import React from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { Bell, Compass, FilePlus2, Home, ListChecks, LogOut, Shield } from "lucide-react";
import { useAuthStore } from "../store/useAuthStore";
import { OfflineBanner } from "../components/ui/OfflineBanner";

export const CitizenLayout: React.FC = () => {
  const { user, clearSession, hasRole } = useAuthStore();
  const navigate = useNavigate();
  const isStaff = hasRole("authority", "analyst", "admin");

  const handleLogout = () => {
    clearSession();
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 pb-16 md:pb-0">
      <OfflineBanner />
      <header className="sticky top-0 z-30 bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
          <Link to="/citizen" className="flex items-center gap-2 font-bold text-civic-900 text-lg">
            <span className="w-7 h-7 rounded-lg bg-civic-700 text-white flex items-center justify-center text-xs font-extrabold">
              LF
            </span>
            LetsFixUP AI
          </Link>

          <nav className="hidden md:flex items-center gap-5 text-sm font-medium text-slate-600">
            <NavLink to="/citizen" end className={({ isActive }) => (isActive ? "text-civic-700 font-semibold" : "hover:text-slate-900")}>
              Home
            </NavLink>
            <NavLink to="/citizen/report" className={({ isActive }) => (isActive ? "text-civic-700 font-semibold" : "hover:text-slate-900")}>
              Report Issue
            </NavLink>
            <NavLink to="/citizen/my-reports" className={({ isActive }) => (isActive ? "text-civic-700 font-semibold" : "hover:text-slate-900")}>
              My Reports
            </NavLink>
            <NavLink to="/citizen/nearby" className={({ isActive }) => (isActive ? "text-civic-700 font-semibold" : "hover:text-slate-900")}>
              Nearby Issues
            </NavLink>
            {isStaff && (
              <NavLink to="/authority" className="inline-flex items-center gap-1 text-emerald-700 font-semibold">
                <Shield className="w-4 h-4" /> Authority Console
              </NavLink>
            )}
          </nav>

          <div className="flex items-center gap-3">
            <Link to="/citizen/notifications" aria-label="Notifications" className="p-2 text-slate-600 hover:text-civic-700">
              <Bell className="w-5 h-5" />
            </Link>
            <span className="hidden sm:inline text-xs font-medium text-slate-600">{user?.full_name}</span>
            <button onClick={handleLogout} title="Sign out" className="p-2 text-slate-500 hover:text-rose-600">
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-6xl w-full mx-auto px-4 py-6">
        <Outlet />
      </main>

      {/* Mobile Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 bg-white border-t border-slate-200 grid grid-cols-4 h-14 z-30 text-[11px] font-medium">
        <NavLink to="/citizen" end className={({ isActive }) => `flex flex-col items-center justify-center gap-0.5 ${isActive ? "text-civic-700" : "text-slate-500"}`}>
          <Home className="w-4 h-4" /> Home
        </NavLink>
        <NavLink to="/citizen/report" className={({ isActive }) => `flex flex-col items-center justify-center gap-0.5 ${isActive ? "text-civic-700" : "text-slate-500"}`}>
          <FilePlus2 className="w-4 h-4" /> Report
        </NavLink>
        <NavLink to="/citizen/my-reports" className={({ isActive }) => `flex flex-col items-center justify-center gap-0.5 ${isActive ? "text-civic-700" : "text-slate-500"}`}>
          <ListChecks className="w-4 h-4" /> My Reports
        </NavLink>
        <NavLink to="/citizen/nearby" className={({ isActive }) => `flex flex-col items-center justify-center gap-0.5 ${isActive ? "text-civic-700" : "text-slate-500"}`}>
          <Compass className="w-4 h-4" /> Nearby
        </NavLink>
      </nav>
    </div>
  );
};

import React from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { BarChart3, ClipboardList, LogOut, Settings, Users } from "lucide-react";
import { useAuthStore } from "../store/useAuthStore";

export const AuthorityLayout: React.FC = () => {
  const { user, clearSession } = useAuthStore();
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-slate-100">
      <aside className="w-full md:w-64 bg-slate-900 text-slate-200 flex flex-col">
        <div className="p-4 border-b border-slate-800">
          <Link to="/authority" className="text-lg font-bold text-white tracking-tight">
            LetsFixUP <span className="text-sky-400">Ops</span>
          </Link>
          <p className="text-xs text-slate-400 mt-0.5">{user?.full_name}</p>
        </div>

        <nav className="flex-1 p-3 space-y-1 text-sm">
          <NavLink
            to="/authority"
            end
            className={({ isActive }) =>
              `flex items-center gap-2.5 px-3 py-2.5 rounded-lg ${
                isActive ? "bg-civic-700 text-white font-semibold" : "hover:bg-slate-800"
              }`
            }
          >
            <ClipboardList className="w-4 h-4" /> Case Triage Queue
          </NavLink>
          <NavLink
            to="/analytics"
            className={({ isActive }) =>
              `flex items-center gap-2.5 px-3 py-2.5 rounded-lg ${
                isActive ? "bg-civic-700 text-white font-semibold" : "hover:bg-slate-800"
              }`
            }
          >
            <BarChart3 className="w-4 h-4" /> Hotspot Analytics
          </NavLink>
          <NavLink
            to="/admin"
            className={({ isActive }) =>
              `flex items-center gap-2.5 px-3 py-2.5 rounded-lg ${
                isActive ? "bg-civic-700 text-white font-semibold" : "hover:bg-slate-800"
              }`
            }
          >
            <Settings className="w-4 h-4" /> Admin & Governance
          </NavLink>
          <NavLink
            to="/citizen"
            className="flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            <Users className="w-4 h-4" /> Switch to Citizen PWA
          </NavLink>
        </nav>

        <div className="p-3 border-t border-slate-800">
          <button
            onClick={() => {
              clearSession();
              navigate("/login");
            }}
            className="w-full flex items-center gap-2 px-3 py-2 text-xs font-medium text-rose-300 hover:bg-slate-800 rounded-lg"
          >
            <LogOut className="w-4 h-4" /> Sign Out
          </button>
        </div>
      </aside>

      <main className="flex-1 p-4 md:p-8 max-w-7xl w-full mx-auto">
        <Outlet />
      </main>
    </div>
  );
};

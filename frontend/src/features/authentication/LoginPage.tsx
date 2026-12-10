import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { authApi } from "../../services/api";
import { useAuthStore } from "../../store/useAuthStore";
import { Card } from "../../components/ui/Card";

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();
  const setSession = useAuthStore((s) => s.setSession);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const data = await authApi.login({ email, password });
      setSession(data.access_token, data.refresh_token, data.user);
      const roles: string[] = data.user.memberships?.map((m: any) => m.role) || [];
      if (roles.some((r) => ["authority", "analyst", "admin"].includes(r))) {
        navigate("/authority");
      } else {
        navigate("/citizen");
      }
    } catch (err: any) {
      setError(err.response?.data?.error?.message || "Invalid login credentials.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 px-4">
      <Card className="max-w-md w-full p-6 space-y-5">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Sign in to LetsFixUP AI</h1>
          <p className="text-sm text-slate-500 mt-1">
            Report civic issues or access your authorized municipal workspace.
          </p>
        </div>

        {error && <div className="p-3 rounded-lg bg-rose-50 text-rose-700 text-xs">{error}</div>}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-civic-700 text-white py-2.5 text-sm font-semibold hover:bg-civic-900"
          >
            {loading ? "Authenticating..." : "Sign In"}
          </button>
        </form>

        <div className="p-3 rounded-lg bg-slate-100 text-xs text-slate-600">
          <strong>Demo Authority Officer:</strong> authority@letsfixup.in / CivicOps#2026
        </div>

        <p className="text-center text-xs text-slate-600">
          New citizen user?{" "}
          <Link to="/register" className="text-civic-700 font-semibold hover:underline">
            Create an account
          </Link>
        </p>
      </Card>
    </div>
  );
};

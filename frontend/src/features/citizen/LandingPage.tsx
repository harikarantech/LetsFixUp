import React from "react";
import { Link } from "react-router-dom";
import { Camera, MapPin, ShieldCheck, Sparkles } from "lucide-react";
import { ScopeDisclaimer } from "../../components/ui/ScopeDisclaimer";

export const LandingPage: React.FC = () => (
  <div className="min-h-screen bg-slate-50 flex flex-col">
    <header className="bg-white border-b border-slate-200">
      <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
        <span className="font-bold text-xl text-civic-900">LetsFixUP AI</span>
        <div className="flex items-center gap-3">
          <Link to="/login" className="text-sm font-semibold text-slate-700 hover:text-civic-700">
            Sign In
          </Link>
          <Link
            to="/register"
            className="px-4 py-2 rounded-lg bg-civic-700 text-white text-sm font-semibold hover:bg-civic-900"
          >
            Get Started
          </Link>
        </div>
      </div>
    </header>

    <main className="flex-1 max-w-5xl mx-auto px-4 py-14 space-y-12">
      <section className="text-center space-y-5">
        <span className="inline-block px-3 py-1 rounded-full bg-civic-100 text-civic-700 text-xs font-semibold">
          India-Wide Civic & Environmental Intelligence Platform
        </span>
        <h1 className="text-3xl sm:text-5xl font-extrabold text-slate-900 tracking-tight">
          Report public problems. Track evidence-backed resolution.
        </h1>
        <p className="max-w-2xl mx-auto text-base sm:text-lg text-slate-600">
          Snap a photo, tag the location in English, Tamil, or Hindi, and follow transparent workflow
          milestones from intake to verified repair.
        </p>
        <div className="flex flex-wrap justify-center gap-4 pt-2">
          <Link
            to="/register"
            className="px-6 py-3 rounded-xl bg-civic-700 text-white font-semibold hover:bg-civic-900"
          >
            Report an Issue
          </Link>
          <Link
            to="/login"
            className="px-6 py-3 rounded-xl bg-white border border-slate-300 text-slate-800 font-semibold hover:bg-slate-100"
          >
            Authority & Analyst Login
          </Link>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-2">
          <Camera className="w-6 h-6 text-civic-600" />
          <h3 className="font-bold text-slate-900">Privacy-First Evidence</h3>
          <p className="text-sm text-slate-600">
            Automatic EXIF stripping on uploaded photos and coarsened public map pins protect reporter safety.
          </p>
        </div>
        <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-2">
          <Sparkles className="w-6 h-6 text-civic-600" />
          <h3 className="font-bold text-slate-900">Assistive Multilingual AI</h3>
          <p className="text-sm text-slate-600">
            Supports English, Tamil, and Hindi descriptions, detects duplicate clusters, and explains priority scores.
          </p>
        </div>
        <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-2">
          <ShieldCheck className="w-6 h-6 text-civic-600" />
          <h3 className="font-bold text-slate-900">Auditable Resolution</h3>
          <p className="text-sm text-slate-600">
            Immutable status history with post-repair evidence and citizen verification or reopen rights.
          </p>
        </div>
      </section>

      <ScopeDisclaimer />
    </main>
  </div>
);

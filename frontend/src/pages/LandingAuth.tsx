import React, { useState } from 'react';
import { ShieldCheck, Sparkles, Wrench, Building2, ArrowRight, CheckCircle2 } from 'lucide-react';
import { BrandLogo } from '../components/BrandLogo';
import { apiFetch, setToken } from '../api/client';

interface LandingAuthProps {
  onLoginSuccess: () => void;
}

export const LandingAuth: React.FC<LandingAuthProps> = ({ onLoginSuccess }) => {
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [usn, setUsn] = useState('');
  const [role, setRole] = useState('student');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      if (mode === 'register') {
        await apiFetch('/auth/register', {
          method: 'POST',
          body: JSON.stringify({ email, password, full_name: fullName, role, usn: usn || undefined }),
        });
      }
      const data = await apiFetch<{ access_token: string }>('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });
      setToken(data.access_token);
      onLoginSuccess();
    } catch (err: any) {
      setError(err.message || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  const quickDemoLogin = async (demoEmail: string) => {
    setError('');
    setLoading(true);
    try {
      const data = await apiFetch<{ access_token: string }>('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email: demoEmail, password: 'CampusFix@2026' }),
      });
      setToken(data.access_token);
      onLoginSuccess();
    } catch (err: any) {
      setError(err.message || 'Demo login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
        <BrandLogo />
        <div className="hidden md:flex items-center gap-6 text-sm font-medium text-slate-600">
          <span>Jawaharlal Nehru New College of Engineering (JNNCE)</span>
          <span className="px-3 py-1 rounded-full bg-electric-500/10 text-electric-600 text-xs font-semibold">
            Smart Campus OS
          </span>
        </div>
      </header>

      <main className="flex-1 max-w-7xl w-full mx-auto px-6 py-10 grid lg:grid-cols-12 gap-10 items-center">
        {/* Left Hero */}
        <div className="lg:col-span-7 space-y-6">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-navy-900 text-cyanaccent-400 text-xs font-semibold tracking-wide">
            <Sparkles className="w-3.5 h-3.5" />
            One Campus. One Platform. Smarter JNNCE.
          </div>
          <h1 className="text-4xl sm:text-5xl font-extrabold text-navy-900 tracking-tight leading-tight">
            The Unified Smart Campus Operating System for <span className="text-electric-500">JNNCE Shivamogga</span>
          </h1>
          <p className="text-lg text-slate-600 max-w-2xl">
            Report infrastructure issues with AI-assisted routing, track maintenance in real time, book campus facilities,
            explore events, and access academic, hostel, library, and transport services from one place.
          </p>

          <div className="grid sm:grid-cols-2 gap-4 pt-2">
            {[
              { icon: Wrench, title: 'End-to-End Issue Resolution', desc: 'SUBMITTED → VERIFIED → ASSIGNED → RESOLVED lifecycle with SLA tracking.' },
              { icon: Sparkles, title: 'CampusFix AI Intelligence', desc: 'Auto-categorization, duplicate detection, vision tags, and RAG assistant.' },
              { icon: Building2, title: 'All Campus Services', desc: 'Hostels, Canteen, Transport, Library, Placements, Events & Marketplace.' },
              { icon: ShieldCheck, title: '4 Role-Based Portals', desc: 'Dedicated workflows for Students, Faculty, Maintenance Staff & Admin.' },
            ].map((item) => (
              <div key={item.title} className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm flex gap-3">
                <div className="w-10 h-10 rounded-xl bg-electric-500/10 text-electric-600 flex items-center justify-center shrink-0">
                  <item.icon className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="font-semibold text-navy-900 text-sm">{item.title}</h3>
                  <p className="text-xs text-slate-500 mt-0.5">{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Right Auth Card */}
        <div className="lg:col-span-5">
          <div className="bg-white rounded-3xl border border-slate-200 shadow-xl p-7 space-y-6">
            <div className="flex rounded-xl bg-slate-100 p-1">
              <button
                type="button"
                onClick={() => setMode('login')}
                className={`flex-1 py-2 text-sm font-semibold rounded-lg transition ${mode === 'login' ? 'bg-white text-navy-900 shadow-sm' : 'text-slate-500'}`}
              >
                Sign In
              </button>
              <button
                type="button"
                onClick={() => setMode('register')}
                className={`flex-1 py-2 text-sm font-semibold rounded-lg transition ${mode === 'register' ? 'bg-white text-navy-900 shadow-sm' : 'text-slate-500'}`}
              >
                Register
              </button>
            </div>

            {error && (
              <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-700 text-xs font-medium">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              {mode === 'register' && (
                <>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name</label>
                    <input
                      type="text"
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="e.g. Ananya Rao"
                      className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm focus:ring-2 focus:ring-electric-500 focus:border-electric-500 outline-none"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-semibold text-slate-700 mb-1">Role</label>
                      <select
                        value={role}
                        onChange={(e) => setRole(e.target.value)}
                        className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm bg-white outline-none"
                      >
                        <option value="student">Student</option>
                        <option value="faculty">Faculty</option>
                        <option value="maintenance">Maintenance</option>
                      </select>
                    </div>
                    <div>
                      <label className="block text-xs font-semibold text-slate-700 mb-1">USN (Students)</label>
                      <input
                        type="text"
                        value={usn}
                        onChange={(e) => setUsn(e.target.value)}
                        placeholder="4JN23CS001"
                        className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm outline-none"
                      />
                    </div>
                  </div>
                </>
              )}

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">College Email</label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="name@jnnce.ac.in"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm focus:ring-2 focus:ring-electric-500 focus:border-electric-500 outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Password</label>
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm focus:ring-2 focus:ring-electric-500 focus:border-electric-500 outline-none"
                />
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 rounded-xl bg-electric-500 hover:bg-electric-600 text-white font-semibold text-sm flex items-center justify-center gap-2 transition disabled:opacity-60"
              >
                {loading ? 'Please wait...' : mode === 'login' ? 'Sign In to CampusFix' : 'Create Account'}
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>
          </div>
        </div>
      </main>
    </div>
  );
};

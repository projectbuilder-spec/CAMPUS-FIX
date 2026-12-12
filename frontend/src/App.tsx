import React, { useEffect, useState } from 'react';
import {
  Home, PlusCircle, ClipboardList, MapPin, GraduationCap, Building2, BookOpen,
  Bus, Calendar, Briefcase, PackageSearch, ShoppingBag, Sparkles, Bell, User,
  BarChart3, LogOut, Menu, X, ChevronLeft, ChevronRight, MessageSquare, Shield, Sun, Moon
} from 'lucide-react';
import { apiFetch, clearToken, getToken } from './api/client';
import { BrandLogo } from './components/BrandLogo';
import { LandingAuth } from './pages/LandingAuth';
import { ComplaintsModule } from './pages/ComplaintsModule';
import { CampusMapPage, CampusAIPage, AnalyticsPage, GenericCampusModule } from './pages/CampusModules';

interface NavItem {
  id: string;
  label: string;
  icon: React.FC<any>;
}

const NAV_BY_ROLE: Record<string, NavItem[]> = {
  student: [
    { id: 'home', label: 'Home', icon: Home },
    { id: 'report', label: 'Report Issue', icon: PlusCircle },
    { id: 'complaints', label: 'My Complaints', icon: ClipboardList },
    { id: 'map', label: 'Campus Map', icon: MapPin },
    { id: 'academics', label: 'Academics', icon: GraduationCap },
    { id: 'hostel', label: 'Hostel', icon: Building2 },
    { id: 'library', label: 'Library', icon: BookOpen },
    { id: 'transport', label: 'Transport', icon: Bus },
    { id: 'events', label: 'Events', icon: Calendar },
    { id: 'placement', label: 'Placement', icon: Briefcase },
    { id: 'lost-found', label: 'Lost & Found', icon: PackageSearch },
    { id: 'marketplace', label: 'Marketplace', icon: ShoppingBag },
    { id: 'facilities', label: 'Book Facilities', icon: Building2 },
    { id: 'feedback', label: 'Feedback', icon: MessageSquare },
    { id: 'ai', label: 'Campus AI', icon: Sparkles },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'profile', label: 'Profile', icon: User },
  ],
  faculty: [
    { id: 'home', label: 'Dashboard', icon: Home },
    { id: 'academics', label: 'Department', icon: GraduationCap },
    { id: 'complaints', label: 'Complaints', icon: ClipboardList },
    { id: 'facilities', label: 'Facilities', icon: Building2 },
    { id: 'events', label: 'Events', icon: Calendar },
    { id: 'analytics', label: 'Reports', icon: BarChart3 },
    { id: 'ai', label: 'Campus AI', icon: Sparkles },
    { id: 'profile', label: 'Profile', icon: User },
  ],
  maintenance: [
    { id: 'home', label: 'Dashboard', icon: Home },
    { id: 'complaints', label: 'Assigned Tasks', icon: ClipboardList },
    { id: 'notifications', label: 'Notifications', icon: Bell },
    { id: 'profile', label: 'Profile', icon: User },
  ],
  admin: [
    { id: 'analytics', label: 'Overview', icon: BarChart3 },
    { id: 'complaints', label: 'Complaints', icon: ClipboardList },
    { id: 'academics', label: 'Departments', icon: GraduationCap },
    { id: 'facilities', label: 'Campus Facilities', icon: Building2 },
    { id: 'hostel', label: 'Hostel', icon: Building2 },
    { id: 'transport', label: 'Transport', icon: Bus },
    { id: 'library', label: 'Library', icon: BookOpen },
    { id: 'events', label: 'Events', icon: Calendar },
    { id: 'placement', label: 'Placement', icon: Briefcase },
    { id: 'feedback', label: 'Feedback', icon: MessageSquare },
    { id: 'ai', label: 'AI Insights', icon: Sparkles },
    { id: 'profile', label: 'Settings', icon: Shield },
  ],
};

const THEMES: Record<string, { name: string; gradient: string; badge: string; hero: string; dot: string }> = {
  ocean: {
    name: 'Ocean',
    gradient: 'from-indigo-600 to-cyan-500',
    badge: 'bg-indigo-500/10 text-indigo-600 dark:text-indigo-300',
    hero: 'from-slate-950 via-indigo-950 to-cyan-900',
    dot: 'bg-cyan-400',
  },
  aurora: {
    name: 'Aurora',
    gradient: 'from-emerald-500 to-teal-500',
    badge: 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-300',
    hero: 'from-slate-950 via-emerald-950 to-teal-900',
    dot: 'bg-emerald-400',
  },
  sunset: {
    name: 'Sunset',
    gradient: 'from-rose-500 to-amber-500',
    badge: 'bg-rose-500/10 text-rose-600 dark:text-rose-300',
    hero: 'from-slate-950 via-rose-950 to-amber-900',
    dot: 'bg-amber-400',
  },
  cyber: {
    name: 'Cyber',
    gradient: 'from-fuchsia-600 to-violet-600',
    badge: 'bg-fuchsia-500/10 text-fuchsia-600 dark:text-fuchsia-300',
    hero: 'from-slate-950 via-fuchsia-950 to-violet-900',
    dot: 'bg-fuchsia-400',
  },
};

export default function App() {
  const [user, setUser] = useState<any>(null);
  const [authChecked, setAuthChecked] = useState(false);
  const [activeTab, setActiveTab] = useState('home');
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [darkMode, setDarkMode] = useState(false);
  const [palette, setPalette] = useState('ocean');
  const [announcements, setAnnouncements] = useState<any[]>([]);
  const [notifications, setNotifications] = useState<any[]>([]);

  const theme = THEMES[palette] || THEMES.ocean;

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode);
  }, [darkMode]);

  const loadSession = async () => {
    if (!getToken()) {
      setAuthChecked(true);
      return;
    }
    try {
      const me = await apiFetch('/auth/me');
      setUser(me);
      setActiveTab(me.role_name === 'admin' ? 'analytics' : 'home');
      const [anns, notifs] = await Promise.all([
        apiFetch('/campus/announcements'),
        apiFetch('/campus/notifications'),
      ]);
      setAnnouncements(anns);
      setNotifications(notifs);
    } catch {
      clearToken();
      setUser(null);
    } finally {
      setAuthChecked(true);
    }
  };

  useEffect(() => {
    loadSession();
  }, []);

  if (!authChecked) {
    return <div className="min-h-screen flex items-center justify-center text-sm text-slate-500">Loading CampusFix...</div>;
  }

  if (!user) {
    return <LandingAuth onLoginSuccess={loadSession} />;
  }

  const navItems = NAV_BY_ROLE[user.role_name] || NAV_BY_ROLE.student;

  const renderContent = () => {
    if (activeTab === 'report') return <ComplaintsModule role={user.role_name} mode="report" />;
    if (activeTab === 'complaints') return <ComplaintsModule role={user.role_name} mode="list" />;
    if (activeTab === 'map') return <CampusMapPage />;
    if (activeTab === 'ai') return <CampusAIPage role={user.role_name} />;
    if (activeTab === 'analytics') return <AnalyticsPage />;
    if (['hostel', 'canteen', 'transport', 'library', 'events', 'placement', 'lost-found', 'marketplace', 'facilities', 'feedback', 'academics'].includes(activeTab)) {
      return <GenericCampusModule moduleKey={activeTab} />;
    }
    if (activeTab === 'notifications') {
      return (
        <div className="max-w-3xl space-y-4">
          <h2 className="text-2xl font-bold text-navy-900">Notification Center</h2>
          {notifications.length === 0 ? (
            <div className="bg-white p-8 rounded-2xl border border-slate-200 text-center text-sm text-slate-500">No notifications yet.</div>
          ) : (
            notifications.map((n) => (
              <div key={n.id} className={`p-4 rounded-2xl border ${n.is_read ? 'bg-white border-slate-200' : 'bg-electric-500/5 border-electric-500/30'}`}>
                <div className="font-semibold text-sm text-navy-900">{n.title}</div>
                <p className="text-xs text-slate-600 mt-0.5">{n.message}</p>
              </div>
            ))
          )}
        </div>
      );
    }
    if (activeTab === 'profile') {
      return (
        <div className="max-w-xl bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-sm">
          <h2 className="text-2xl font-bold text-navy-900">User Profile</h2>
          <div className="space-y-2 text-sm">
            <p><strong>Name:</strong> {user.full_name}</p>
            <p><strong>Email:</strong> {user.email}</p>
            <p><strong>Role:</strong> <span className="uppercase font-semibold text-electric-600">{user.role_name}</span></p>
            <p><strong>Campus Contribution Points:</strong> {user.points} pts</p>
            <p><strong>Verified JNNCE Account:</strong> {user.is_verified ? 'Yes' : 'Pending'}</p>
          </div>
        </div>
      );
    }

    // Default Home / Dashboard
    return (
      <div className="space-y-6">
        <div className={`bg-gradient-to-r ${theme.hero} rounded-3xl p-6 sm:p-8 text-white flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl border border-white/10`}>
          <div>
            <p className="text-white/70 text-xs font-semibold uppercase tracking-wider">JNNCE Smart Campus OS</p>
            <h1 className="text-2xl sm:text-3xl font-bold mt-1">Welcome back, {user.full_name}</h1>
            <p className="text-slate-300 text-sm mt-1">One Campus. One Platform. Smarter JNNCE.</p>
          </div>
          {user.role_name === 'student' && (
            <button
              onClick={() => setActiveTab('report')}
              className={`px-5 py-3 rounded-xl bg-gradient-to-r ${theme.gradient} text-white font-semibold text-sm flex items-center gap-2 shrink-0 shadow-lg transition-all active:scale-95`}
            >
              <PlusCircle className="w-4 h-4" /> Report an Issue
            </button>
          )}
        </div>

        <div className="grid lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
            <h3 className="font-bold text-navy-900">College Announcements</h3>
            {announcements.length === 0 ? (
              <p className="text-sm text-slate-500">No announcements.</p>
            ) : (
              announcements.map((a) => (
                <div key={a.id} className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-electric-600">{a.category}</span>
                    <span className="text-[11px] text-slate-400">{new Date(a.created_at).toLocaleDateString()}</span>
                  </div>
                  <h4 className="font-semibold text-navy-900 text-sm">{a.title}</h4>
                  <p className="text-xs text-slate-600">{a.content}</p>
                </div>
              ))
            )}
          </div>

          <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-3">
            <h3 className="font-bold text-navy-900">Quick Access</h3>
            <div className="grid grid-cols-2 gap-2.5">
              {navItems.slice(1, 7).map((item) => (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className="p-3 rounded-xl border border-slate-200 hover:border-electric-500 hover:bg-electric-500/5 text-left transition"
                >
                  <item.icon className="w-5 h-5 text-electric-500 mb-1.5" />
                  <div className="text-xs font-semibold text-navy-900">{item.label}</div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 dark:text-slate-100 flex transition-colors duration-200">
      {/* Desktop Sidebar */}
      <aside className={`hidden md:flex flex-col bg-slate-950 text-white border-r border-slate-800/80 transition-all duration-200 ${collapsed ? 'w-20' : 'w-64'} shrink-0`}>
        <div className="p-4 flex items-center justify-between border-b border-white/10">
          {!collapsed && <BrandLogo light size="sm" />}
          <button onClick={() => setCollapsed(!collapsed)} className="p-1.5 rounded-lg hover:bg-white/10 text-slate-300">
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        </div>
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {navItems.map((item) => {
            const active = activeTab === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-150 ${
                  active ? `bg-gradient-to-r ${theme.gradient} text-white shadow-md` : 'text-slate-300 hover:bg-white/10 hover:text-white'
                }`}
              >
                <item.icon className="w-4 h-4 shrink-0" />
                {!collapsed && <span className="truncate">{item.label}</span>}
              </button>
            );
          })}
        </nav>
        <div className="p-3 border-t border-white/10">
          <button
            onClick={() => { clearToken(); setUser(null); }}
            className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-slate-300 hover:bg-white/10 hover:text-white"
          >
            <LogOut className="w-4 h-4 shrink-0" />
            {!collapsed && <span>Sign Out</span>}
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden flex">
          <div className="w-64 bg-navy-900 text-white flex flex-col p-4">
            <div className="flex items-center justify-between mb-6">
              <BrandLogo light size="sm" />
              <button onClick={() => setMobileOpen(false)}><X className="w-5 h-5" /></button>
            </div>
            <nav className="flex-1 space-y-1 overflow-y-auto">
              {navItems.map((item) => (
                <button
                  key={item.id}
                  onClick={() => { setActiveTab(item.id); setMobileOpen(false); }}
                  className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium ${
                    activeTab === item.id ? 'bg-electric-500 text-white' : 'text-slate-300'
                  }`}
                >
                  <item.icon className="w-4 h-4" />
                  <span>{item.label}</span>
                </button>
              ))}
            </nav>
            <button onClick={() => { clearToken(); setUser(null); }} className="flex items-center gap-2 text-sm text-slate-300 pt-4 border-t border-white/10">
              <LogOut className="w-4 h-4" /> Sign Out
            </button>
          </div>
          <div className="flex-1 bg-black/40" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0 pb-16 md:pb-0">
        <header className="bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border-b border-slate-200 dark:border-slate-800 px-4 sm:px-6 py-3.5 flex items-center justify-between sticky top-0 z-30 transition-colors">
          <div className="flex items-center gap-3">
            <button onClick={() => setMobileOpen(true)} className="md:hidden p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800">
              <Menu className="w-5 h-5 text-navy-900 dark:text-white" />
            </button>
            <span className="text-sm font-semibold text-navy-900 dark:text-white capitalize">{activeTab.replace('-', ' ')}</span>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => setDarkMode(!darkMode)}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:scale-105 transition-all"
              title="Toggle Theme"
            >
              {darkMode ? <Sun className="w-3.5 h-3.5 text-amber-400" /> : <Moon className="w-3.5 h-3.5 text-electric-600" />}
              <span>{darkMode ? 'Bright' : 'Dark'}</span>
            </button>
            <span className={`text-xs font-semibold px-2.5 py-1 rounded-full ${theme.badge} uppercase`}>
              {user.role_name}
            </span>
            <button onClick={() => setActiveTab('notifications')} className="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 relative">
              <Bell className="w-4 h-4 text-slate-600 dark:text-slate-300" />
              {notifications.some((n) => !n.is_read) && (
                <span className="w-2 h-2 rounded-full bg-indigo-500 absolute top-1.5 right-1.5" />
              )}
            </button>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">
          {renderContent()}
        </main>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 bg-white border-t border-slate-200 flex justify-around py-2 z-40">
        {navItems.slice(0, 4).map((item) => (
          <button
            key={item.id}
            onClick={() => setActiveTab(item.id)}
            className={`flex flex-col items-center gap-0.5 text-[10px] font-medium ${
              activeTab === item.id ? 'text-electric-600' : 'text-slate-500'
            }`}
          >
            <item.icon className="w-5 h-5" />
            <span>{item.label}</span>
          </button>
        ))}
      </nav>
    </div>
  );
}

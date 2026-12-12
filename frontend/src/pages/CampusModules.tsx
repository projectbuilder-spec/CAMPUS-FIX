import React, { useEffect, useState } from 'react';
import {
  MapPin, Sparkles, Send, ThumbsUp, BookOpen, Bus, Utensils,
  Calendar, Briefcase, ShoppingBag, PackageSearch, Building2, MessageSquare, Mic, Volume2
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts';
import { apiFetch } from '../api/client';

export const CampusMapPage: React.FC = () => {
  const [buildings, setBuildings] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);

  useEffect(() => {
    apiFetch('/campus/buildings').then(setBuildings).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">JNNCE Smart Campus Map</h2>
        <p className="text-sm text-slate-500">Configurable campus locations. Administrators can update or verify official map coordinates.</p>
      </div>
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 rounded-2xl border border-slate-700 overflow-hidden shadow-lg bg-slate-900 relative h-[450px]">
          <iframe
            title="JNNCE Satellite Map"
            src="https://maps.google.com/maps?q=Jawaharlal+Nehru+New+College+of+Engineering,+Navule,+Shivamogga&t=k&z=18&ie=UTF8&iwloc=&output=embed"
            className="w-full h-full border-0"
            loading="lazy"
            allowFullScreen
          />
        </div>
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-sm">
          <h3 className="font-bold text-navy-900">Campus Locations</h3>
          <div className="space-y-2 max-h-72 overflow-y-auto">
            {buildings.map((b) => (
              <div
                key={b.id}
                onClick={() => setSelected(b)}
                className={`p-3 rounded-xl border cursor-pointer transition ${selected?.id === b.id ? 'border-electric-500 bg-electric-500/5' : 'border-slate-200 hover:bg-slate-50'}`}
              >
                <div className="font-semibold text-sm text-navy-900">{b.name}</div>
                <div className="text-xs text-slate-500">{b.description} • QR: {b.qr_code}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export const CampusAIPage: React.FC<{ role: string }> = ({ role }) => {
  const [prompt, setPrompt] = useState('');
  const [messages, setMessages] = useState<{ sender: 'user' | 'ai'; text: string; sources?: string[] }[]>([
    { sender: 'ai', text: 'Hello! I am CampusFix AI for JNNCE Shivamogga. Ask me about announcements, transport routes, hostels, library books, or complaint procedures.' },
  ]);
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);

  const startVoiceInput = () => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert('Voice input is supported in Chrome/Edge browsers.');
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang = 'en-IN';
    recognition.onstart = () => setListening(true);
    recognition.onend = () => setListening(false);
    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setPrompt(transcript);
    };
    recognition.start();
  };

  const speakText = (text: string) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = 'en-IN';
      window.speechSynthesis.speak(utterance);
    }
  };

  const sendPrompt = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim()) return;
    const q = prompt;
    setPrompt('');
    setMessages((m) => [...m, { sender: 'user', text: q }]);
    setLoading(true);
    try {
      if (role === 'admin' && q.toLowerCase().includes('which')) {
        const res = await apiFetch('/campus/ai/admin-query', { method: 'POST', body: JSON.stringify({ prompt: q }) });
        setMessages((m) => [...m, { sender: 'ai', text: res.answer, sources: ['Authorized Admin Analytics'] }]);
      } else {
        const res = await apiFetch('/campus/ai/chat', { method: 'POST', body: JSON.stringify({ prompt: q }) });
        setMessages((m) => [...m, { sender: 'ai', text: res.response, sources: res.sources }]);
      }
    } catch (err: any) {
      setMessages((m) => [...m, { sender: 'ai', text: err.message || 'Unable to process query.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl space-y-4">
      <div>
        <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2">
          <Sparkles className="w-6 h-6 text-electric-500" /> CampusFix AI Assistant
        </h2>
        <p className="text-sm text-slate-500">Grounded strictly in authorized JNNCE CampusFix records.</p>
      </div>
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm flex flex-col h-[500px]">
        <div className="flex-1 p-5 overflow-y-auto space-y-4">
          {messages.map((m, idx) => (
            <div key={idx} className={`flex ${m.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm whitespace-pre-line ${m.sender === 'user' ? 'bg-electric-500 text-white' : 'bg-slate-100 text-navy-900'}`}>
                {m.text}
                {m.sender === 'ai' && (
                  <button
                    type="button"
                    onClick={() => speakText(m.text)}
                    className="ml-2 inline-flex items-center text-slate-400 hover:text-electric-600"
                    title="Read aloud"
                  >
                    <Volume2 className="w-3.5 h-3.5" />
                  </button>
                )}
                {m.sources && m.sources.length > 0 && (
                  <div className="mt-2 pt-2 border-t border-slate-200/60 text-[11px] text-slate-500">
                    Sources: {m.sources.join(', ')}
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && <div className="text-xs text-slate-400">CampusFix AI is thinking...</div>}
        </div>
        <form onSubmit={sendPrompt} className="p-4 border-t border-slate-200 flex gap-2">
          <button
            type="button"
            onClick={startVoiceInput}
            className={`px-3 py-2.5 rounded-xl border text-sm flex items-center justify-center transition ${listening ? 'bg-rose-500 text-white border-rose-500 animate-pulse' : 'border-slate-300 text-slate-600 hover:bg-slate-100'}`}
            title="Voice Assistant"
          >
            <Mic className="w-4 h-4" />
          </button>
          <input
            type="text"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Ask about JNNCE, coding, placements, or high-demand tech skills..."
            className="flex-1 px-4 py-2.5 rounded-xl border border-slate-300 text-sm outline-none focus:ring-2 focus:ring-electric-500"
          />
          <button type="submit" className="px-4 py-2.5 rounded-xl bg-electric-500 text-white font-semibold text-sm flex items-center gap-1.5">
            <Send className="w-4 h-4" /> Send
          </button>
        </form>
      </div>
    </div>
  );
};

export const AnalyticsPage: React.FC = () => {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch('/campus/analytics/overview').then(setData).catch(console.error);
  }, []);

  if (!data) return <div className="p-6 text-sm text-slate-500">Loading analytics...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-navy-900">Campus Analytics & Insights</h2>
        <p className="text-sm text-slate-500">Live metrics derived directly from JNNCE CampusFix database records.</p>
      </div>
      <div className="grid sm:grid-cols-4 gap-4">
        {[
          { label: 'Total Complaints', value: data.kpis.total_complaints },
          { label: 'Resolved', value: data.kpis.resolved_complaints },
          { label: 'Pending', value: data.kpis.pending_complaints },
          { label: 'Registered Users', value: data.kpis.total_users },
        ].map((k) => (
          <div key={k.label} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
            <div className="text-xs font-semibold text-slate-500 uppercase">{k.label}</div>
            <div className="text-3xl font-extrabold text-navy-900 mt-1">{k.value}</div>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h3 className="font-bold text-navy-900 mb-4">Complaints by Category</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.by_category}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h3 className="font-bold text-navy-900 mb-4">Complaints by Building</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.by_building}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#06B6D4" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export const GenericCampusModule: React.FC<{ moduleKey: string }> = ({ moduleKey }) => {
  const [data, setData] = useState<any>(null);
  const [jamsStatus, setJamsStatus] = useState<any>(null);
  const [msg, setMsg] = useState('');

  useEffect(() => {
    setData(null);
    setJamsStatus(null);
    setMsg('');
    const map: Record<string, string> = {
      hostel: '/campus/hostels',
      canteen: '/campus/canteen',
      transport: '/campus/transport',
      library: '/campus/library',
      events: '/campus/events',
      placement: '/campus/placements',
      'lost-found': '/campus/lost-found',
      marketplace: '/campus/marketplace',
      facilities: '/campus/facilities',
      feedback: '/campus/feedback',
      academics: '/campus/departments',
    };
    const endpoint = map[moduleKey];
    if (endpoint) apiFetch(endpoint).then(setData).catch(console.error);
    if (moduleKey === 'academics') {
      apiFetch('/jams/status').then(setJamsStatus).catch(console.error);
    }
  }, [moduleKey]);

  if (!data) return <div className="p-6 text-sm text-slate-500">Loading {moduleKey}...</div>;

  return (
    <div className="space-y-6">
      {msg && <div className="p-3 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm">{msg}</div>}

      {moduleKey === 'hostel' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2"><Building2 className="w-6 h-6 text-electric-500" /> Hostel & Mess Management</h2>
          <div className="grid md:grid-cols-2 gap-4">
            {data.hostels?.map((h: any) => (
              <div key={h.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                <h3 className="font-bold text-navy-900">{h.name}</h3>
                <p className="text-xs text-slate-500 mt-1">Type: {h.hostel_type} • Total Rooms: {h.total_rooms}</p>
              </div>
            ))}
          </div>
          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
            <h3 className="font-bold text-navy-900 mb-3">Mess Menu</h3>
            {data.mess_menu?.map((m: any) => (
              <div key={m.id} className="text-sm space-y-1 border-t border-slate-100 pt-2">
                <div className="font-semibold text-electric-600">{m.day_of_week}</div>
                <p className="text-slate-600"><strong>Breakfast:</strong> {m.breakfast} | <strong>Lunch:</strong> {m.lunch} | <strong>Dinner:</strong> {m.dinner}</p>
              </div>
            ))}
          </div>
        </>
      )}

      {moduleKey === 'transport' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2"><Bus className="w-6 h-6 text-electric-500" /> JNNCE Campus Transport (2026-27)</h2>
          {data.official_info && (
            <div className="space-y-4">
              <div className="grid md:grid-cols-3 gap-4">
                <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
                  <div className="text-xs font-semibold text-slate-500 uppercase">Transport Supervisor</div>
                  <div className="font-bold text-navy-900 mt-1">{data.official_info.contacts.supervisor}</div>
                </div>
                <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
                  <div className="text-xs font-semibold text-slate-500 uppercase">Transport Maintenance</div>
                  <div className="font-bold text-navy-900 mt-1">{data.official_info.contacts.maintenance}</div>
                </div>
                <div className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
                  <div className="text-xs font-semibold text-slate-500 uppercase">Chairman & Email</div>
                  <div className="font-semibold text-navy-900 text-xs mt-1">{data.official_info.contacts.chairman}</div>
                  <div className="text-xs text-electric-600">{data.official_info.contacts.email}</div>
                </div>
              </div>

              <div className="grid md:grid-cols-2 gap-4">
                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                  <h3 className="font-bold text-navy-900 mb-3">Morning Pickup Timings</h3>
                  <table className="w-full text-xs text-left">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500">
                        <th className="py-1.5">Bhadravathi</th>
                        <th className="py-1.5">Shivamogga</th>
                        <th className="py-1.5">Class Time</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.official_info.timings_table.map((t: any, i: number) => (
                        <tr key={i} className="border-b border-slate-100">
                          <td className="py-2 font-medium">{t.bhadravathi}</td>
                          <td className="py-2 font-medium">{t.shivamogga}</td>
                          <td className="py-2 text-electric-600 font-semibold">{t.class_time}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2">
                  <h3 className="font-bold text-navy-900">Departure Timings from JNNCE Campus</h3>
                  <p className="text-xs text-slate-700"><strong>Shivamogga Buses:</strong> {data.official_info.campus_departures.shivamogga}</p>
                  <p className="text-xs text-slate-700"><strong>Bhadravathi Buses:</strong> {data.official_info.campus_departures.bhadravathi}</p>
                  <p className="text-[11px] text-amber-700 pt-1">Note: Be present 5 mins early at your stop. Board buses marked JNNCE, NPS, NES, or National English School Chillur.</p>
                </div>
              </div>

              <div className="space-y-2.5">
                <h3 className="font-bold text-navy-900">Official Bus Routes & Pickup Points</h3>
                <div className="grid md:grid-cols-2 gap-3">
                  {data.official_info.official_routes.map((r: any, idx: number) => (
                    <div key={idx} className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
                      <div className="font-bold text-sm text-navy-900">{r.name}</div>
                      <p className="text-xs text-slate-600 mt-1">{r.stops}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </>
      )}

      {moduleKey === 'library' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2"><BookOpen className="w-6 h-6 text-electric-500" /> Library Catalogue</h2>
          <div className="grid md:grid-cols-2 gap-4">
            {data.map((b: any) => (
              <div key={b.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm flex justify-between items-center">
                <div>
                  <h3 className="font-bold text-navy-900">{b.title}</h3>
                  <p className="text-xs text-slate-500">{b.author} • {b.category}</p>
                  <p className="text-xs text-electric-600 font-semibold mt-1">{b.available_copies}/{b.total_copies} available</p>
                </div>
                <button
                  onClick={async () => {
                    await apiFetch(`/campus/library/${b.id}/reserve`, { method: 'POST' });
                    setMsg(`Reserved "${b.title}"`);
                  }}
                  className="px-3 py-1.5 rounded-xl bg-electric-500 text-white text-xs font-semibold"
                >
                  Reserve
                </button>
              </div>
            ))}
          </div>
        </>
      )}

      {moduleKey === 'events' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2"><Calendar className="w-6 h-6 text-electric-500" /> JNNCE Events & Branch Fests</h2>
          {data.structure && (
            <div className="space-y-6">
              <div>
                <h3 className="font-bold text-navy-900 mb-3">A. Common College-Wide Events</h3>
                <div className="grid md:grid-cols-3 gap-4">
                  {data.structure.common.map((c: any) => (
                    <div key={c.name} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2">
                      <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-electric-500/10 text-electric-600">{c.type}</span>
                      <h4 className="font-bold text-navy-900">{c.name}</h4>
                      <p className="text-xs text-slate-600">{c.desc}</p>
                      <a href={c.url} target="_blank" rel="noreferrer" className="inline-block text-xs font-semibold text-electric-600 hover:underline pt-1">
                        Visit Official Page →
                      </a>
                    </div>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="font-bold text-navy-900 mb-3">B. Branch-Wise Events (Hackathon & Culturals)</h3>
                <div className="grid md:grid-cols-2 gap-3">
                  {data.structure.branches.map((b: any) => (
                    <div key={b.code} className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm space-y-1.5">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-navy-900 text-white">{b.code}</span>
                        <span className="font-bold text-sm text-navy-900">{b.name}</span>
                      </div>
                      <p className="text-xs text-slate-600"><strong>Hackathon:</strong> {b.hackathon}</p>
                      <p className="text-xs text-slate-600"><strong>Culturals:</strong> {b.culturals}</p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {data.events?.length > 0 && (
            <div className="space-y-3">
              <h3 className="font-bold text-navy-900">Upcoming Admin-Published Events</h3>
              <div className="grid md:grid-cols-2 gap-4">
                {data.events.map((ev: any) => (
                  <div key={ev.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2">
                    <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-electric-500/10 text-electric-600">{ev.event_type}</span>
                    <h3 className="font-bold text-navy-900">{ev.title}</h3>
                    <p className="text-xs text-slate-600">{ev.description}</p>
                    <div className="flex justify-between items-center pt-2 text-xs text-slate-500">
                      <span>{ev.venue} • {ev.event_date}</span>
                      <button
                        onClick={async () => {
                          const res = await apiFetch(`/campus/events/${ev.id}/register`, { method: 'POST' });
                          setMsg(`Registered! QR Token: ${res.qr_token}`);
                        }}
                        className="px-3 py-1.5 rounded-xl bg-navy-900 text-white font-semibold"
                      >
                        Register
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}

      {moduleKey === 'placement' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2"><Briefcase className="w-6 h-6 text-electric-500" /> JNNCE Placement & Career Hub (2023–2025)</h2>
          {data.analysis && (
            <div className="space-y-4">
              <div className="grid md:grid-cols-2 gap-4">
                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                  <h3 className="font-bold text-navy-900 mb-3">Year-wise Placement Overview</h3>
                  <table className="w-full text-xs text-left">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500">
                        <th className="py-1.5">Academic Year</th>
                        <th className="py-1.5">Total Offers</th>
                        <th className="py-1.5">Highest Package</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.analysis.year_wise.map((y: any, i: number) => (
                        <tr key={i} className="border-b border-slate-100">
                          <td className="py-2 font-semibold">{y.year}</td>
                          <td className="py-2">{y.offers}</td>
                          <td className="py-2 text-electric-600 font-semibold">{y.highest}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                  <h3 className="font-bold text-navy-900 mb-3">NIRF / AICTE Reporting</h3>
                  <table className="w-full text-xs text-left">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500">
                        <th className="py-1.5">Year</th>
                        <th className="py-1.5">Graduating</th>
                        <th className="py-1.5">Placed</th>
                        <th className="py-1.5">Median</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.analysis.nirf_aicte.map((n: any, i: number) => (
                        <tr key={i} className="border-b border-slate-100">
                          <td className="py-2 font-semibold">{n.year}</td>
                          <td className="py-2">{n.graduating}</td>
                          <td className="py-2">{n.placed}</td>
                          <td className="py-2 text-emerald-700 font-semibold">{n.median}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              <div className="grid md:grid-cols-2 gap-4">
                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                  <h3 className="font-bold text-navy-900 mb-3">Branch-wise Placement (2024–25)</h3>
                  <div className="grid grid-cols-2 gap-2">
                    {data.analysis.branch_wise_2024_25.map((b: any) => (
                      <div key={b.branch} className="flex justify-between items-center p-2 rounded-xl bg-slate-50 text-xs">
                        <span className="font-semibold text-navy-900">{b.branch}</span>
                        <span className="font-bold text-electric-600">{b.percentage}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-3">
                  <h3 className="font-bold text-navy-900">Major Recruiting Companies</h3>
                  <div className="flex flex-wrap gap-1.5">
                    {data.analysis.recruiters.map((r: string) => (
                      <span key={r} className="px-2.5 py-1 rounded-full bg-electric-500/10 text-electric-700 text-xs font-semibold">
                        {r}
                      </span>
                    ))}
                  </div>
                  <ul className="text-[11px] text-slate-500 list-disc pl-4 space-y-1">
                    {data.analysis.notes.map((note: string, i: number) => (
                      <li key={i}>{note}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          <div className="space-y-3">
            <h3 className="font-bold text-navy-900">Active Opportunities</h3>
            {(data.opportunities || []).map((p: any) => (
              <div key={p.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                <div className="flex justify-between">
                  <h3 className="font-bold text-navy-900">{p.company_name} — {p.role_title}</h3>
                  <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-cyan-100 text-cyan-800">{p.opportunity_type}</span>
                </div>
                <p className="text-sm text-slate-600 mt-1">{p.description}</p>
                <p className="text-xs text-slate-500 mt-2">Package: {p.package_ctc} • Min CGPA: {p.min_cgpa} • Deadline: {p.deadline}</p>
              </div>
            ))}
          </div>
        </>
      )}

      {moduleKey === 'lost-found' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2"><PackageSearch className="w-6 h-6 text-electric-500" /> Lost & Found</h2>
          <div className="grid md:grid-cols-2 gap-6">
            <div className="space-y-3">
              <h3 className="font-bold text-navy-900">Lost Items</h3>
              {data.lost?.map((i: any) => (
                <div key={i.id} className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
                  <div className="font-semibold text-sm text-navy-900">{i.title}</div>
                  <p className="text-xs text-slate-600">{i.description}</p>
                  <p className="text-[11px] text-slate-400 mt-1">{i.location_lost} • {i.date_lost}</p>
                </div>
              ))}
            </div>
            <div className="space-y-3">
              <h3 className="font-bold text-navy-900">Found Items</h3>
              {data.found?.map((i: any) => (
                <div key={i.id} className="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
                  <div className="font-semibold text-sm text-navy-900">{i.title}</div>
                  <p className="text-xs text-slate-600">{i.description}</p>
                  <p className="text-[11px] text-slate-400 mt-1">{i.location_found} • {i.date_found}</p>
                </div>
              ))}
            </div>
          </div>
        </>
      )}

      {moduleKey === 'facilities' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900">Campus Facility Booking</h2>
          <div className="grid md:grid-cols-3 gap-4">
            {data.map((f: any) => (
              <div key={f.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm space-y-2">
                <h3 className="font-bold text-navy-900">{f.name}</h3>
                <p className="text-xs text-slate-500">{f.facility_type} • Capacity: {f.capacity}</p>
                <button
                  onClick={async () => {
                    await apiFetch('/campus/bookings', {
                      method: 'POST',
                      body: JSON.stringify({ facility_id: f.id, booking_date: '2026-12-20', start_time: '10:00', end_time: '12:00', purpose: 'Department Seminar' }),
                    });
                    setMsg(`Booking request submitted for ${f.name}`);
                  }}
                  className="px-3 py-1.5 rounded-xl bg-electric-500 text-white text-xs font-semibold"
                >
                  Request Booking
                </button>
              </div>
            ))}
          </div>
        </>
      )}

      {moduleKey === 'marketplace' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2"><ShoppingBag className="w-6 h-6 text-electric-500" /> Student Marketplace</h2>
          {data.length === 0 ? (
            <div className="bg-white p-8 rounded-2xl border border-slate-200 text-center text-sm text-slate-500">No active listings yet.</div>
          ) : (
            <div className="grid md:grid-cols-3 gap-4">
              {data.map((m: any) => (
                <div key={m.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                  <h3 className="font-bold text-navy-900">{m.title}</h3>
                  <p className="text-xs text-slate-500">{m.category} • {m.condition}</p>
                  <p className="text-lg font-bold text-electric-600 mt-2">₹{m.price}</p>
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {moduleKey === 'feedback' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900 flex items-center gap-2"><MessageSquare className="w-6 h-6 text-electric-500" /> Student Feedback & Campus Democracy</h2>
          <div className="space-y-3">
            {data.map((fb: any) => (
              <div key={fb.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm flex justify-between items-center">
                <div>
                  <h3 className="font-bold text-navy-900">{fb.subject}</h3>
                  <p className="text-sm text-slate-600">{fb.message}</p>
                </div>
                <button
                  onClick={async () => {
                    await apiFetch(`/campus/feedback/${fb.id}/upvote`, { method: 'POST' });
                    setMsg('Upvoted!');
                  }}
                  className="px-3 py-1.5 rounded-xl border border-slate-200 text-xs font-semibold flex items-center gap-1"
                >
                  <ThumbsUp className="w-3.5 h-3.5 text-electric-500" /> {fb.upvotes}
                </button>
              </div>
            ))}
          </div>
        </>
      )}

      {moduleKey === 'academics' && (
        <>
          <h2 className="text-2xl font-bold text-navy-900">Academic Departments (JNNCE)</h2>
          {jamsStatus && (
            <div className={`p-4 rounded-2xl border text-sm ${jamsStatus.configured ? 'bg-emerald-50 border-emerald-200 text-emerald-900' : 'bg-amber-50 border-amber-200 text-amber-900'}`}>
              <div className="font-bold">JNNCE JAMS API Integration</div>
              <p className="text-xs mt-0.5">{jamsStatus.message}</p>
            </div>
          )}
          <div className="grid md:grid-cols-2 gap-4">
            {data.map((d: any) => (
              <div key={d.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm">
                <span className="text-xs font-mono font-bold text-electric-600">{d.code}</span>
                <h3 className="font-bold text-navy-900">{d.name}</h3>
                <p className="text-xs text-slate-500 mt-1">HOD: {d.hod_name}</p>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
};

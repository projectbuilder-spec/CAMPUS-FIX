import React, { useEffect, useState } from 'react';
import {
  AlertCircle, CheckCircle2, Clock, Sparkles, Search, Upload, UserCheck
} from 'lucide-react';
import { apiFetch } from '../api/client';

interface ComplaintsModuleProps {
  role: string;
  mode: 'report' | 'list';
}

const STATUS_BADGES: Record<string, string> = {
  SUBMITTED: 'bg-slate-100 text-slate-700',
  'UNDER REVIEW': 'bg-amber-100 text-amber-800',
  VERIFIED: 'bg-cyan-100 text-cyan-800',
  ASSIGNED: 'bg-blue-100 text-blue-800',
  'IN PROGRESS': 'bg-indigo-100 text-indigo-800',
  RESOLVED: 'bg-emerald-100 text-emerald-800',
  CLOSED: 'bg-slate-200 text-slate-800',
  REOPENED: 'bg-rose-100 text-rose-800',
};

export const ComplaintsModule: React.FC<ComplaintsModuleProps> = ({ role, mode }) => {
  const [complaints, setComplaints] = useState<any[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [staffList, setStaffList] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');

  // Report form state
  const [category, setCategory] = useState('Infrastructure');
  const [subcategory, setSubcategory] = useState('Broken classroom benches');
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [buildingName, setBuildingName] = useState('Main Academic Block (Demo)');
  const [floor, setFloor] = useState('1st Floor');
  const [roomNumber, setRoomNumber] = useState('');
  const [priority, setPriority] = useState('MEDIUM');
  const [isAnonymous, setIsAnonymous] = useState(false);
  const [aiResult, setAiResult] = useState<any>(null);
  const [visionResult, setVisionResult] = useState<any>(null);
  const [submitMsg, setSubmitMsg] = useState('');

  const loadData = async () => {
    setLoading(true);
    try {
      const [cats, list] = await Promise.all([
        apiFetch('/complaints/categories'),
        apiFetch(`/complaints?${new URLSearchParams({ ...(search ? { search } : {}), ...(statusFilter ? { status: statusFilter } : {}) })}`),
      ]);
      setCategories(cats);
      setComplaints(list);
      if (role === 'admin' || role === 'faculty') {
        const staff = await apiFetch('/campus/admin/staff');
        setStaffList(staff);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [statusFilter]);

  const handleReportSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitMsg('');
    try {
      const res = await apiFetch('/complaints', {
        method: 'POST',
        body: JSON.stringify({
          category,
          subcategory,
          title,
          description,
          building_name: buildingName,
          floor,
          room_number: roomNumber,
          priority,
          is_anonymous: isAnonymous,
        }),
      });
      setAiResult(res.ai_intelligence);
      setSubmitMsg(`Complaint ${res.complaint.complaint_code} submitted successfully!`);
      setTitle('');
      setDescription('');
      setRoomNumber('');
      loadData();
    } catch (err: any) {
      setSubmitMsg(err.message || 'Failed to submit complaint');
    }
  };

  const handleVisionUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    const res = await apiFetch('/complaints/vision-analyze', { method: 'POST', body: fd });
    setVisionResult(res);
  };

  const updateStatus = async (id: number, newStatus: string) => {
    await apiFetch(`/complaints/${id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status: newStatus, remarks: `Updated to ${newStatus}` }),
    });
    loadData();
  };

  const assignStaff = async (id: number, staffId: number) => {
    if (!staffId) return;
    await apiFetch(`/complaints/${id}/assign`, {
      method: 'POST',
      body: JSON.stringify({ staff_id: staffId, resolution_deadline_hours: 48 }),
    });
    loadData();
  };

  if (mode === 'report') {
    const activeCat = categories.find((c) => c.name === category);
    return (
      <div className="max-w-3xl space-y-6">
        <div>
          <h2 className="text-2xl font-bold text-navy-900">Report Campus Issue</h2>
          <p className="text-sm text-slate-500">Submit infrastructure, electrical, sanitation, hostel, or academic facility issues at JNNCE.</p>
        </div>

        {submitMsg && (
          <div className="p-4 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm flex items-center gap-2">
            <CheckCircle2 className="w-5 h-5 shrink-0" />
            <span>{submitMsg}</span>
          </div>
        )}

        {aiResult && (
          <div className="p-4 rounded-2xl bg-electric-500/5 border border-electric-500/20 text-sm space-y-1">
            <div className="flex items-center gap-1.5 font-semibold text-electric-600">
              <Sparkles className="w-4 h-4" /> AI Complaint Intelligence
            </div>
            <p className="text-slate-700">Suggested Category: <strong>{aiResult.ai_suggested_category}</strong> | Priority: <strong>{aiResult.ai_suggested_priority}</strong></p>
            {aiResult.similar_complaints?.length > 0 && (
              <p className="text-amber-700 text-xs">Possible similar complaints: {aiResult.similar_complaints.join(', ')}</p>
            )}
          </div>
        )}

        <form onSubmit={handleReportSubmit} className="bg-white rounded-2xl border border-slate-200 p-6 space-y-4 shadow-sm">
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Category</label>
              <select
                value={category}
                onChange={(e) => {
                  setCategory(e.target.value);
                  const found = categories.find((c) => c.name === e.target.value);
                  if (found?.subcategories?.[0]) setSubcategory(found.subcategories[0]);
                }}
                className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm bg-white"
              >
                {categories.map((c) => (
                  <option key={c.id} value={c.name}>{c.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Subcategory</label>
              <select
                value={subcategory}
                onChange={(e) => setSubcategory(e.target.value)}
                className="w-full px-3 py-2.5 rounded-xl border border-slate-300 text-sm bg-white"
              >
                {(activeCat?.subcategories || [subcategory]).map((sub: string) => (
                  <option key={sub} value={sub}>{sub}</option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Issue Title</label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Broken classroom bench in CSB-202"
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Detailed Description</label>
            <textarea
              required
              rows={3}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Describe the issue clearly..."
              className="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm"
            />
          </div>

          <div className="grid sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Building</label>
              <input
                type="text"
                value={buildingName}
                onChange={(e) => setBuildingName(e.target.value)}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Floor</label>
              <input
                type="text"
                value={floor}
                onChange={(e) => setFloor(e.target.value)}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Room Number</label>
              <input
                type="text"
                value={roomNumber}
                onChange={(e) => setRoomNumber(e.target.value)}
                placeholder="e.g. CSB-202"
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm"
              />
            </div>
          </div>

          <div className="grid sm:grid-cols-2 gap-4 items-center">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Priority</label>
              <select
                value={priority}
                onChange={(e) => setPriority(e.target.value)}
                className="w-full px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
              >
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
                <option value="CRITICAL">Critical (Safety/Urgent)</option>
              </select>
            </div>
            <label className="flex items-center gap-2 text-sm text-slate-700 pt-4 cursor-pointer">
              <input type="checkbox" checked={isAnonymous} onChange={(e) => setIsAnonymous(e.target.checked)} className="rounded" />
              Submit anonymously
            </label>
          </div>

          <div className="p-4 rounded-xl border border-dashed border-slate-300 bg-slate-50">
            <label className="flex items-center gap-2 text-xs font-semibold text-slate-700 cursor-pointer">
              <Upload className="w-4 h-4 text-electric-500" />
              Upload Issue Photo (Optional AI Vision Analysis)
              <input type="file" accept="image/*" onChange={handleVisionUpload} className="hidden" />
            </label>
            {visionResult && (
              <div className="mt-2 text-xs text-slate-600">
                AI Vision Suggestion: <strong>{visionResult.predictions?.[0]?.label}</strong> ({Math.round((visionResult.predictions?.[0]?.confidence || 0) * 100)}% confidence) — <span className="italic">{visionResult.disclaimer}</span>
              </div>
            )}
          </div>

          <button type="submit" className="px-6 py-2.5 rounded-xl bg-electric-500 hover:bg-electric-600 text-white font-semibold text-sm">
            Submit Complaint
          </button>
        </form>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-navy-900">
            {role === 'student' ? 'My Complaints' : role === 'maintenance' ? 'Assigned Maintenance Tasks' : 'Campus Complaints & Issue Management'}
          </h2>
          <p className="text-sm text-slate-500">Track status, assign maintenance staff, and verify resolutions.</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && loadData()}
              placeholder="Search code or title..."
              className="pl-9 pr-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
            />
          </div>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-2 rounded-xl border border-slate-300 text-sm bg-white"
          >
            <option value="">All Statuses</option>
            {Object.keys(STATUS_BADGES).map((s) => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-slate-500">Loading complaints...</div>
      ) : complaints.length === 0 ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-10 text-center space-y-2">
          <AlertCircle className="w-8 h-8 text-slate-400 mx-auto" />
          <p className="font-semibold text-navy-900">No complaints found</p>
          <p className="text-xs text-slate-500">Try adjusting your filters or submit a new campus issue.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {complaints.map((c) => (
            <div key={c.id} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex flex-col lg:flex-row lg:items-center justify-between gap-4">
              <div className="space-y-1.5">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-mono font-semibold text-electric-600 bg-electric-500/10 px-2.5 py-0.5 rounded-md">
                    {c.complaint_code}
                  </span>
                  <span className={`text-xs font-semibold px-2.5 py-0.5 rounded-full ${STATUS_BADGES[c.status] || 'bg-slate-100'}`}>
                    {c.status}
                  </span>
                  <span className="text-xs font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                    {c.priority}
                  </span>
                  <span className="text-xs text-slate-500">{c.category} • {c.subcategory}</span>
                </div>
                <h3 className="font-semibold text-navy-900">{c.title}</h3>
                <p className="text-sm text-slate-600">{c.description}</p>
                <div className="flex items-center gap-4 text-xs text-slate-500 pt-1">
                  <span>{c.building_name || 'Campus'} {c.room_number ? `• Room ${c.room_number}` : ''}</span>
                  <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> {new Date(c.created_at).toLocaleDateString()}</span>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2 shrink-0">
                {(role === 'admin' || role === 'faculty') && (
                  <>
                    <select
                      onChange={(e) => assignStaff(c.id, Number(e.target.value))}
                      defaultValue=""
                      className="px-2.5 py-1.5 rounded-lg border border-slate-300 text-xs bg-white"
                    >
                      <option value="" disabled>Assign Staff...</option>
                      {staffList.map((s) => (
                        <option key={s.id} value={s.id}>{s.full_name}</option>
                      ))}
                    </select>
                    {c.status === 'SUBMITTED' && (
                      <button onClick={() => updateStatus(c.id, 'VERIFIED')} className="px-3 py-1.5 rounded-lg bg-cyan-600 text-white text-xs font-semibold">
                        Verify
                      </button>
                    )}
                    {c.status === 'RESOLVED' && (
                      <button onClick={() => updateStatus(c.id, 'CLOSED')} className="px-3 py-1.5 rounded-lg bg-navy-900 text-white text-xs font-semibold">
                        Close
                      </button>
                    )}
                  </>
                )}

                {role === 'maintenance' && (
                  <>
                    {c.status === 'ASSIGNED' && (
                      <button onClick={() => updateStatus(c.id, 'IN PROGRESS')} className="px-3 py-1.5 rounded-lg bg-indigo-600 text-white text-xs font-semibold flex items-center gap-1">
                        <UserCheck className="w-3.5 h-3.5" /> Start Work
                      </button>
                    )}
                    {c.status === 'IN PROGRESS' && (
                      <button onClick={() => updateStatus(c.id, 'RESOLVED')} className="px-3 py-1.5 rounded-lg bg-emerald-600 text-white text-xs font-semibold">
                        Mark Resolved
                      </button>
                    )}
                  </>
                )}

                {role === 'student' && (c.status === 'RESOLVED' || c.status === 'CLOSED') && (
                  <button onClick={() => updateStatus(c.id, 'REOPENED')} className="px-3 py-1.5 rounded-lg border border-rose-300 text-rose-700 text-xs font-semibold">
                    Reopen
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

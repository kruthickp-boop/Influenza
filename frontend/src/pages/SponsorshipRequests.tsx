import React, { useState, useEffect } from 'react';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import StatusBadge from '../components/StatusBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import { Check, X, Clock } from 'lucide-react';

const SponsorshipRequests: React.FC = () => {
  const { user } = useAuth();
  const [requests, setRequests] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('');

  const fetchRequests = async () => {
    try {
      const res = await api.get('/api/sponsorships');
      setRequests(res.data.sponsorships || res.data.requests || []);
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  useEffect(() => { fetchRequests(); }, []);

  const handleAction = async (id: number, status: string) => {
    try {
      await api.put(`/api/sponsorships/${id}`, { status });
      fetchRequests();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Action failed');
    }
  };

  const filtered = filter ? requests.filter(r => r.status === filter) : requests;

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-slate-900 mb-6">Sponsorship Requests</h1>

      {/* Tabs */}
      <div className="flex bg-slate-100 rounded-lg p-1 mb-6 w-fit">
        {['', 'pending', 'accepted', 'rejected', 'completed'].map(s => (
          <button key={s} onClick={() => setFilter(s)}
            className={`px-4 py-2 text-sm font-medium rounded-md transition-all ${filter === s ? 'bg-white shadow text-slate-900' : 'text-slate-500 hover:text-slate-700'}`}>
            {s ? s.charAt(0).toUpperCase() + s.slice(1) : 'All'} ({s ? requests.filter(r => r.status === s).length : requests.length})
          </button>
        ))}
      </div>

      {filtered.length === 0 ? (
        <div className="text-center py-20 bg-white rounded-xl border border-slate-200">
          <Clock className="w-12 h-12 mx-auto mb-3 text-slate-300" />
          <p className="text-slate-500">No {filter || ''} requests found</p>
        </div>
      ) : (
        <div className="space-y-4">
          {filtered.map(r => (
            <div key={r.id} className="bg-white rounded-xl border border-slate-200 p-6">
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="font-semibold text-slate-900">{r.campaign_title || 'Campaign'}</h3>
                    <StatusBadge status={r.status} />
                  </div>
                  <p className="text-sm text-slate-500">
                    {user?.role === 'influencer'
                      ? `From: ${r.company_name || 'Company'}`
                      : `To: ${r.influencer_name || 'Influencer'}`}
                  </p>
                  {r.message && <p className="text-sm text-slate-600 mt-2 bg-slate-50 p-3 rounded-lg">{r.message}</p>}
                  {r.response_message && (
                    <p className="text-sm text-slate-600 mt-2 bg-blue-50 p-3 rounded-lg">
                      <span className="font-medium">Response:</span> {r.response_message}
                    </p>
                  )}
                  <p className="text-xs text-slate-400 mt-2">{r.created_at ? new Date(r.created_at).toLocaleDateString() : ''}</p>
                </div>
                <div className="flex gap-2 shrink-0">
                  {user?.role === 'influencer' && r.status === 'pending' && (
                    <>
                      <button onClick={() => handleAction(r.id, 'accepted')}
                        className="flex items-center gap-1 px-4 py-2 bg-green-600 text-white rounded-lg text-sm font-medium hover:bg-green-700">
                        <Check className="w-4 h-4" /> Accept
                      </button>
                      <button onClick={() => handleAction(r.id, 'rejected')}
                        className="flex items-center gap-1 px-4 py-2 bg-red-600 text-white rounded-lg text-sm font-medium hover:bg-red-700">
                        <X className="w-4 h-4" /> Reject
                      </button>
                    </>
                  )}
                  {user?.role === 'company' && r.status === 'accepted' && (
                    <button onClick={() => handleAction(r.id, 'completed')}
                      className="flex items-center gap-1 px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium hover:bg-blue-700">
                      <Check className="w-4 h-4" /> Mark Complete
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default SponsorshipRequests;

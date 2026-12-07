import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import StatusBadge from '../components/StatusBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import { Briefcase, DollarSign, Target, Users, Send } from 'lucide-react';

const CampaignDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();
  const [campaign, setCampaign] = useState<any>(null);
  const [requests, setRequests] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [applying, setApplying] = useState(false);
  const [applyMsg, setApplyMsg] = useState('');
  const [applied, setApplied] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await api.get(`/api/campaigns/${id}`);
        setCampaign(res.data);
        if (user?.role === 'company') {
          const reqRes = await api.get('/api/sponsorships');
          setRequests((reqRes.data.sponsorships || reqRes.data.requests || []).filter((r: any) => r.campaign_id === parseInt(id!)));
        }
      } catch (err) { console.error(err); }
      finally { setLoading(false); }
    };
    fetchData();
  }, [id, user]);

  const handleApply = async () => {
    if (!user?.profile) return;
    setApplying(true);
    try {
      await api.post('/api/sponsorships', {
        campaign_id: parseInt(id!),
        influencer_id: (user.profile as any).id,
        message: applyMsg || 'I would love to collaborate on this campaign!',
      });
      setApplied(true);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to apply');
    } finally { setApplying(false); }
  };

  if (loading) return <LoadingSpinner />;
  if (!campaign) return <div className="text-center py-20 text-slate-400">Campaign not found</div>;

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="bg-white rounded-xl border border-slate-200 p-8 mb-6">
        <div className="flex items-start justify-between gap-4">
          <div>
            <div className="flex items-center gap-3 mb-2">
              <h1 className="text-2xl font-bold text-slate-900">{campaign.title}</h1>
              <StatusBadge status={campaign.status} />
            </div>
            {campaign.company_name && <p className="text-sm text-slate-500 mb-4">by {campaign.company_name}</p>}
            <p className="text-slate-600 mb-6">{campaign.description || 'No description provided.'}</p>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="flex items-center gap-2 text-sm text-slate-500">
                <DollarSign className="w-4 h-4 text-green-500" />
                <span>${campaign.budget?.toLocaleString() || 'Not specified'}</span>
              </div>
              <div className="flex items-center gap-2 text-sm text-slate-500">
                <Target className="w-4 h-4 text-purple-500" />
                <span>{campaign.preferred_niche || 'Any niche'}</span>
              </div>
              <div className="flex items-center gap-2 text-sm text-slate-500">
                <Briefcase className="w-4 h-4 text-blue-500" />
                <span>{campaign.preferred_platform || 'Any platform'}</span>
              </div>
              <div className="flex items-center gap-2 text-sm text-slate-500">
                <Users className="w-4 h-4 text-teal-500" />
                <span>Min {(campaign.min_followers || 0).toLocaleString()} followers</span>
              </div>
            </div>
          </div>
          {user?.role === 'company' && (
            <Link to={`/campaigns/${id}/edit`} className="px-4 py-2 border border-slate-200 rounded-lg text-sm text-slate-600 hover:bg-slate-50 shrink-0">Edit</Link>
          )}
        </div>
      </div>

      {/* Influencer: Apply */}
      {user?.role === 'influencer' && campaign.status === 'active' && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6">
          {applied ? (
            <div className="text-center py-4">
              <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <Send className="w-6 h-6 text-green-600" />
              </div>
              <p className="font-semibold text-green-700">Application sent!</p>
            </div>
          ) : (
            <>
              <h3 className="text-lg font-semibold text-slate-900 mb-3">Interested in this campaign?</h3>
              <textarea value={applyMsg} onChange={e => setApplyMsg(e.target.value)} rows={3}
                className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none mb-3"
                placeholder="Write a message to the company (optional)..." />
              <button onClick={handleApply} disabled={applying}
                className="px-6 py-2 bg-[#6C2BD9] text-white rounded-lg font-medium hover:bg-purple-700 disabled:opacity-50 flex items-center gap-2">
                <Send className="w-4 h-4" /> {applying ? 'Sending...' : 'Apply Now'}
              </button>
            </>
          )}
        </div>
      )}

      {/* Company: Requests for this campaign */}
      {user?.role === 'company' && (
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">Sponsorship Requests ({requests.length})</h3>
          {requests.length === 0 ? (
            <p className="text-slate-400 text-center py-8">No requests for this campaign yet</p>
          ) : (
            <div className="space-y-3">
              {requests.map(r => (
                <div key={r.id} className="flex items-center justify-between p-4 rounded-lg border border-slate-100 hover:bg-slate-50">
                  <div>
                    <p className="font-medium text-slate-900">{r.influencer_name || 'Influencer'}</p>
                    <p className="text-xs text-slate-400 mt-1">{r.message || 'No message'}</p>
                  </div>
                  <StatusBadge status={r.status} />
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default CampaignDetail;

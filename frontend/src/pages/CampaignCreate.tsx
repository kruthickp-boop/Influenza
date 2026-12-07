import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import api from '../api';
import LoadingSpinner from '../components/LoadingSpinner';

const NICHES = ['Technology','Fitness','Beauty','Music','Food','Travel','Fashion','Gaming','Business','Health','Sports','Education','Entertainment'];

const CampaignCreate: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const isEdit = !!id;
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [fetching, setFetching] = useState(isEdit);
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    title: '', description: '', budget: '', status: 'active',
    preferred_niche: '', preferred_platform: 'Instagram',
    min_followers: '', min_engagement_rate: '', target_audience: '',
  });

  useEffect(() => {
    if (isEdit) {
      api.get(`/api/campaigns/${id}`).then(res => {
        const c = res.data;
        setForm({
          title: c.title || '', description: c.description || '',
          budget: c.budget?.toString() || '', status: c.status || 'active',
          preferred_niche: c.preferred_niche || '', preferred_platform: c.preferred_platform || 'Instagram',
          min_followers: c.min_followers?.toString() || '', min_engagement_rate: c.min_engagement_rate?.toString() || '',
          target_audience: c.target_audience || '',
        });
      }).catch(() => setError('Failed to load campaign'))
        .finally(() => setFetching(false));
    }
  }, [id, isEdit]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.title) { setError('Title is required'); return; }
    setLoading(true); setError('');
    try {
      const payload = {
        ...form,
        budget: form.budget ? parseFloat(form.budget) : null,
        min_followers: form.min_followers ? parseInt(form.min_followers) : 0,
        min_engagement_rate: form.min_engagement_rate ? parseFloat(form.min_engagement_rate) : 0,
      };
      if (isEdit) {
        await api.put(`/api/campaigns/${id}`, payload);
      } else {
        await api.post('/api/campaigns', payload);
      }
      navigate('/campaigns');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to save campaign');
    } finally { setLoading(false); }
  };

  if (fetching) return <LoadingSpinner />;

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-slate-900 mb-6">{isEdit ? 'Edit Campaign' : 'Create Campaign'}</h1>
      <div className="bg-white rounded-xl border border-slate-200 p-8">
        {error && <div className="mb-4 p-3 bg-red-50 text-red-600 rounded-lg text-sm">{error}</div>}
        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Campaign Title *</label>
            <input type="text" value={form.title} onChange={e => setForm({...form, title: e.target.value})}
              className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none" placeholder="e.g. Summer Product Launch" />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
            <textarea value={form.description} onChange={e => setForm({...form, description: e.target.value})} rows={4}
              className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none" placeholder="Describe what you're looking for..." />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Budget ($)</label>
              <input type="number" value={form.budget} onChange={e => setForm({...form, budget: e.target.value})}
                className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none" placeholder="10000" />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Status</label>
              <select value={form.status} onChange={e => setForm({...form, status: e.target.value})}
                className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none">
                <option value="active">Active</option>
                <option value="paused">Paused</option>
                <option value="completed">Completed</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Preferred Niche</label>
              <select value={form.preferred_niche} onChange={e => setForm({...form, preferred_niche: e.target.value})}
                className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none">
                <option value="">Any Niche</option>
                {NICHES.map(n => <option key={n} value={n}>{n}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Platform</label>
              <select value={form.preferred_platform} onChange={e => setForm({...form, preferred_platform: e.target.value})}
                className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none">
                <option value="Instagram">Instagram</option>
                <option value="YouTube">YouTube</option>
                <option value="TikTok">TikTok</option>
                <option value="Twitter">Twitter</option>
                <option value="Facebook">Facebook</option>
                <option value="LinkedIn">LinkedIn</option>
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Min Followers</label>
              <input type="number" value={form.min_followers} onChange={e => setForm({...form, min_followers: e.target.value})}
                className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none" placeholder="0" />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Min Engagement Rate (%)</label>
              <input type="number" step="0.1" value={form.min_engagement_rate} onChange={e => setForm({...form, min_engagement_rate: e.target.value})}
                className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none" placeholder="0" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Target Audience</label>
            <textarea value={form.target_audience} onChange={e => setForm({...form, target_audience: e.target.value})} rows={2}
              className="w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none" placeholder="e.g. Tech enthusiasts, 18-35 years old" />
          </div>
          <div className="flex gap-3 pt-4">
            <button type="submit" disabled={loading}
              className="px-8 py-3 bg-[#6C2BD9] text-white rounded-lg font-semibold hover:bg-purple-700 disabled:opacity-50 transition-colors">
              {loading ? 'Saving...' : isEdit ? 'Update Campaign' : 'Create Campaign'}
            </button>
            <button type="button" onClick={() => navigate('/campaigns')}
              className="px-8 py-3 border border-slate-200 rounded-lg text-slate-600 hover:bg-slate-50 transition-colors">Cancel</button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CampaignCreate;

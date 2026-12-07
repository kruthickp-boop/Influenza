import React, { useState } from 'react';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import { Save } from 'lucide-react';

const Settings: React.FC = () => {
  const { user, updateUser } = useAuth();
  const [saving, setSaving] = useState(false);
  const [success, setSuccess] = useState('');
  const [error, setError] = useState('');

  // General
  const [name, setName] = useState(user?.name || '');
  const [email, setEmail] = useState(user?.email || '');

  // Influencer
  const [bio, setBio] = useState((user?.profile as any)?.bio || '');
  const [niche, setNiche] = useState((user?.profile as any)?.niche || '');
  const [platform, setPlatform] = useState((user?.profile as any)?.platform || 'Instagram');
  const [followers, setFollowers] = useState((user?.profile as any)?.followers?.toString() || '0');
  const [avgLikes, setAvgLikes] = useState((user?.profile as any)?.avg_likes?.toString() || '0');
  const [avgComments, setAvgComments] = useState((user?.profile as any)?.avg_comments?.toString() || '0');
  const [avgShares, setAvgShares] = useState((user?.profile as any)?.avg_shares?.toString() || '0');
  const [avgViews, setAvgViews] = useState((user?.profile as any)?.avg_views?.toString() || '0');
  const [engagementRate, setEngagementRate] = useState((user?.profile as any)?.engagement_rate?.toString() || '0');
  const [rateMin, setRateMin] = useState((user?.profile as any)?.rate_min?.toString() || '');
  const [rateMax, setRateMax] = useState((user?.profile as any)?.rate_max?.toString() || '');
  const [location, setLocation] = useState((user?.profile as any)?.location || '');
  const [website, setWebsite] = useState((user?.profile as any)?.website || '');

  // Company
  const [companyName, setCompanyName] = useState((user?.profile as any)?.company_name || '');
  const [industry, setIndustry] = useState((user?.profile as any)?.industry || '');
  const [budgetMin, setBudgetMin] = useState((user?.profile as any)?.budget_min?.toString() || '');
  const [budgetMax, setBudgetMax] = useState((user?.profile as any)?.budget_max?.toString() || '');
  const [description, setDescription] = useState((user?.profile as any)?.description || '');

  const NICHES = ['Technology','Fitness','Beauty','Music','Food','Travel','Fashion','Gaming','Business','Health','Sports','Education','Entertainment'];

  const handleSave = async () => {
    setSaving(true); setError(''); setSuccess('');
    try {
      if (user?.role === 'influencer') {
        await api.put('/api/influencers/profile', {
          bio, niche, platform, location, website,
          followers: parseInt(followers) || 0,
          avg_likes: parseFloat(avgLikes) || 0,
          avg_comments: parseFloat(avgComments) || 0,
          avg_shares: parseFloat(avgShares) || 0,
          avg_views: parseFloat(avgViews) || 0,
          engagement_rate: parseFloat(engagementRate) || 0,
          rate_min: rateMin ? parseFloat(rateMin) : null,
          rate_max: rateMax ? parseFloat(rateMax) : null,
        });
      } else if (user?.role === 'company') {
        await api.put('/api/companies/profile', {
          company_name: companyName, industry, description, website,
          budget_min: budgetMin ? parseFloat(budgetMin) : null,
          budget_max: budgetMax ? parseFloat(budgetMax) : null,
        });
      }
      // Refresh user data
      const res = await api.get('/api/auth/me');
      updateUser(res.data);
      setSuccess('Profile updated successfully!');
      setTimeout(() => setSuccess(''), 3000);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to update profile');
    } finally { setSaving(false); }
  };

  const inputClass = "w-full px-4 py-3 rounded-lg border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none transition";

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-slate-900 mb-6">Account Settings</h1>

      {success && <div className="mb-4 p-3 bg-green-50 text-green-600 rounded-lg text-sm">{success}</div>}
      {error && <div className="mb-4 p-3 bg-red-50 text-red-600 rounded-lg text-sm">{error}</div>}

      {/* General */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">General Information</h2>
        <div className="grid md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Name</label>
            <input type="text" value={name} onChange={e => setName(e.target.value)} className={inputClass} />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
            <input type="email" value={email} onChange={e => setEmail(e.target.value)} className={inputClass} disabled />
          </div>
        </div>
      </div>

      {/* Role-specific fields */}
      {user?.role === 'influencer' && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">Influencer Profile</h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Bio</label>
              <textarea value={bio} onChange={e => setBio(e.target.value)} rows={3} className={inputClass} placeholder="Tell brands about yourself..." />
            </div>
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Niche</label>
                <select value={niche} onChange={e => setNiche(e.target.value)} className={inputClass}>
                  <option value="">Select niche</option>
                  {NICHES.map(n => <option key={n} value={n}>{n}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Platform</label>
                <select value={platform} onChange={e => setPlatform(e.target.value)} className={inputClass}>
                  {['Instagram','YouTube','TikTok','Twitter','Facebook','LinkedIn'].map(p => <option key={p} value={p}>{p}</option>)}
                </select>
              </div>
            </div>
            <div className="grid md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Followers</label>
                <input type="number" value={followers} onChange={e => setFollowers(e.target.value)} className={inputClass} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Avg Likes</label>
                <input type="number" value={avgLikes} onChange={e => setAvgLikes(e.target.value)} className={inputClass} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Avg Comments</label>
                <input type="number" value={avgComments} onChange={e => setAvgComments(e.target.value)} className={inputClass} />
              </div>
            </div>
            <div className="grid md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Avg Shares</label>
                <input type="number" value={avgShares} onChange={e => setAvgShares(e.target.value)} className={inputClass} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Avg Views</label>
                <input type="number" value={avgViews} onChange={e => setAvgViews(e.target.value)} className={inputClass} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Engagement Rate (%)</label>
                <input type="number" step="0.01" value={engagementRate} onChange={e => setEngagementRate(e.target.value)} className={inputClass} />
              </div>
            </div>
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Min Rate ($)</label>
                <input type="number" value={rateMin} onChange={e => setRateMin(e.target.value)} className={inputClass} placeholder="e.g. 500" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Max Rate ($)</label>
                <input type="number" value={rateMax} onChange={e => setRateMax(e.target.value)} className={inputClass} placeholder="e.g. 5000" />
              </div>
            </div>
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Location</label>
                <input type="text" value={location} onChange={e => setLocation(e.target.value)} className={inputClass} placeholder="City, Country" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Website</label>
                <input type="text" value={website} onChange={e => setWebsite(e.target.value)} className={inputClass} placeholder="https://..." />
              </div>
            </div>
          </div>
        </div>
      )}

      {user?.role === 'company' && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">Company Profile</h2>
          <div className="space-y-4">
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Company Name</label>
                <input type="text" value={companyName} onChange={e => setCompanyName(e.target.value)} className={inputClass} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Industry</label>
                <input type="text" value={industry} onChange={e => setIndustry(e.target.value)} className={inputClass} placeholder="e.g. Technology" />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
              <textarea value={description} onChange={e => setDescription(e.target.value)} rows={3} className={inputClass} placeholder="About your company..." />
            </div>
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Min Budget ($)</label>
                <input type="number" value={budgetMin} onChange={e => setBudgetMin(e.target.value)} className={inputClass} />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Max Budget ($)</label>
                <input type="number" value={budgetMax} onChange={e => setBudgetMax(e.target.value)} className={inputClass} />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Website</label>
              <input type="text" value={website} onChange={e => setWebsite(e.target.value)} className={inputClass} placeholder="https://..." />
            </div>
          </div>
        </div>
      )}

      <button onClick={handleSave} disabled={saving}
        className="flex items-center gap-2 px-6 py-3 bg-[#6C2BD9] text-white rounded-lg font-semibold hover:bg-purple-700 disabled:opacity-50 transition-colors">
        <Save className="w-5 h-5" /> {saving ? 'Saving...' : 'Save Changes'}
      </button>
    </div>
  );
};

export default Settings;

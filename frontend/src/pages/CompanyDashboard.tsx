import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import StatCard from '../components/StatCard';
import StatusBadge from '../components/StatusBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import { Briefcase, Users, Heart, CheckCircle, Plus, Search, BarChart3 } from 'lucide-react';

const CompanyDashboard: React.FC = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState({ campaigns: 0, pending: 0, saved: 0, accepted: 0 });
  const [campaigns, setCampaigns] = useState<any[]>([]);
  const [requests, setRequests] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [campRes, reqRes, savedRes] = await Promise.all([
          api.get('/api/campaigns'),
          api.get('/api/sponsorships'),
          api.get('/api/saved'),
        ]);
        const camps = campRes.data.campaigns || [];
        const reqs = reqRes.data.sponsorships || reqRes.data.requests || [];
        const saved = savedRes.data.saved || [];
        setCampaigns(camps.slice(0, 5));
        setRequests(reqs.slice(0, 5));
        setStats({
          campaigns: camps.length,
          pending: reqs.filter((r: any) => r.status === 'pending').length,
          saved: saved.length,
          accepted: reqs.filter((r: any) => r.status === 'accepted').length,
        });
      } catch (err) { console.error(err); }
      finally { setLoading(false); }
    };
    fetchData();
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Welcome, {user?.profile?.company_name || user?.name}!</h1>
          <p className="text-slate-500">Here's your company dashboard overview</p>
        </div>
        <div className="flex gap-3">
          <Link to="/campaigns/create" className="flex items-center gap-2 px-4 py-2 bg-[#6C2BD9] text-white rounded-lg text-sm font-medium hover:bg-purple-700"><Plus className="w-4 h-4" /> Create Campaign</Link>
          <Link to="/discover" className="flex items-center gap-2 px-4 py-2 border border-slate-200 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50"><Search className="w-4 h-4" /> Discover</Link>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard icon={Briefcase} label="Active Campaigns" value={stats.campaigns} />
        <StatCard icon={Users} label="Pending Requests" value={stats.pending} iconColor="text-amber-500" iconBgColor="bg-amber-100" />
        <StatCard icon={Heart} label="Saved Influencers" value={stats.saved} iconColor="text-pink-500" iconBgColor="bg-pink-100" />
        <StatCard icon={CheckCircle} label="Collaborations" value={stats.accepted} iconColor="text-green-500" iconBgColor="bg-green-100" />
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        {/* Recent Campaigns */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-slate-900">Recent Campaigns</h2>
            <Link to="/campaigns" className="text-sm text-[#6C2BD9] hover:underline">View all</Link>
          </div>
          {campaigns.length === 0 ? (
            <div className="text-center py-8 text-slate-400">
              <Briefcase className="w-10 h-10 mx-auto mb-2 opacity-50" />
              <p>No campaigns yet</p>
              <Link to="/campaigns/create" className="text-sm text-[#6C2BD9] hover:underline mt-1 inline-block">Create your first</Link>
            </div>
          ) : (
            <div className="space-y-3">
              {campaigns.map(c => (
                <Link key={c.id} to={`/campaigns/${c.id}`} className="flex items-center justify-between p-3 rounded-lg hover:bg-slate-50 transition-colors">
                  <div>
                    <p className="font-medium text-slate-900 text-sm">{c.title}</p>
                    <p className="text-xs text-slate-400">{c.preferred_niche || 'All niches'} · ${c.budget?.toLocaleString() || 'N/A'}</p>
                  </div>
                  <StatusBadge status={c.status} />
                </Link>
              ))}
            </div>
          )}
        </div>

        {/* Recent Requests */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-slate-900">Recent Sponsorship Requests</h2>
            <Link to="/sponsorship-requests" className="text-sm text-[#6C2BD9] hover:underline">View all</Link>
          </div>
          {requests.length === 0 ? (
            <div className="text-center py-8 text-slate-400">
              <Users className="w-10 h-10 mx-auto mb-2 opacity-50" />
              <p>No requests yet</p>
            </div>
          ) : (
            <div className="space-y-3">
              {requests.map(r => (
                <div key={r.id} className="flex items-center justify-between p-3 rounded-lg hover:bg-slate-50">
                  <div>
                    <p className="font-medium text-slate-900 text-sm">{r.influencer_name || 'Influencer'}</p>
                    <p className="text-xs text-slate-400">{r.campaign_title || 'Campaign'}</p>
                  </div>
                  <StatusBadge status={r.status} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Quick Links */}
      <div className="mt-8 grid grid-cols-2 md:grid-cols-4 gap-4">
        {[
          { to: '/discover', icon: Search, label: 'Discover Influencers', color: 'from-purple-500 to-purple-600' },
          { to: '/saved', icon: Heart, label: 'Saved Influencers', color: 'from-pink-500 to-rose-600' },
          { to: '/analytics', icon: BarChart3, label: 'Analytics', color: 'from-teal-500 to-teal-600' },
          { to: '/sponsorship-requests', icon: Users, label: 'Manage Requests', color: 'from-blue-500 to-blue-600' },
        ].map((link, i) => (
          <Link key={i} to={link.to} className="p-5 rounded-xl bg-white border border-slate-200 hover:shadow-md transition-all hover:-translate-y-0.5 group">
            <div className={`w-10 h-10 rounded-lg bg-gradient-to-br ${link.color} flex items-center justify-center mb-3 group-hover:scale-110 transition-transform`}>
              <link.icon className="w-5 h-5 text-white" />
            </div>
            <p className="text-sm font-medium text-slate-900">{link.label}</p>
          </Link>
        ))}
      </div>
    </div>
  );
};

export default CompanyDashboard;

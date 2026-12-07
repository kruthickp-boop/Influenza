import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import StatCard from '../components/StatCard';
import StatusBadge from '../components/StatusBadge';
import SentimentBadge from '../components/SentimentBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import { Users, ThumbsUp, MessageCircle, TrendingUp, Settings, BarChart3, Briefcase } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const InfluencerDashboard: React.FC = () => {
  const { user } = useAuth();
  const [requests, setRequests] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const profile = user?.profile as any;

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await api.get('/api/sponsorships');
        setRequests(res.data.sponsorships || res.data.requests || []);
      } catch (err) { console.error(err); }
      finally { setLoading(false); }
    };
    fetchData();
  }, []);

  if (loading) return <LoadingSpinner />;

  const engagementData = [
    { name: 'Likes', value: profile?.avg_likes || 0 },
    { name: 'Comments', value: profile?.avg_comments || 0 },
    { name: 'Shares', value: profile?.avg_shares || 0 },
    { name: 'Views', value: profile?.avg_views || 0 },
  ].filter(d => d.value > 0);

  const sentimentLabel = profile?.sentiment_score > 0.05 ? 'Positive' : profile?.sentiment_score < -0.05 ? 'Negative' : 'Neutral';
  const activeCollabs = requests.filter(r => r.status === 'accepted').length;
  const pendingReqs = requests.filter(r => r.status === 'pending').length;

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Welcome, {user?.name}!</h1>
          <p className="text-slate-500">Your influencer dashboard</p>
        </div>
        <div className="flex gap-3">
          <Link to="/campaigns" className="flex items-center gap-2 px-4 py-2 bg-[#6C2BD9] text-white rounded-lg text-sm font-medium hover:bg-purple-700"><Briefcase className="w-4 h-4" /> Browse Campaigns</Link>
          <Link to="/settings" className="flex items-center gap-2 px-4 py-2 border border-slate-200 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50"><Settings className="w-4 h-4" /> Edit Profile</Link>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard icon={Users} label="Followers" value={(profile?.followers || 0).toLocaleString()} />
        <StatCard icon={TrendingUp} label="Engagement Rate" value={`${(profile?.engagement_rate || 0).toFixed(2)}%`} iconColor="text-teal-500" iconBgColor="bg-teal-100" />
        <StatCard icon={MessageCircle} label="Pending Requests" value={pendingReqs} iconColor="text-amber-500" iconBgColor="bg-amber-100" />
        <StatCard icon={ThumbsUp} label="Active Collabs" value={activeCollabs} iconColor="text-green-500" iconBgColor="bg-green-100" />
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        {/* Engagement Chart */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">Engagement Metrics</h2>
          {engagementData.length > 0 ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={engagementData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="value" fill="#6C2BD9" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[250px] flex items-center justify-center text-slate-400 text-sm">
              <div className="text-center">
                <BarChart3 className="w-10 h-10 mx-auto mb-2 opacity-50" />
                <p>Update your profile to see metrics</p>
                <Link to="/settings" className="text-[#6C2BD9] text-sm hover:underline">Go to Settings</Link>
              </div>
            </div>
          )}
        </div>

        {/* Sentiment & Prediction */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">AI Insights</h2>
          <div className="space-y-5">
            <div>
              <p className="text-sm text-slate-500 mb-2">Audience Sentiment</p>
              <div className="flex items-center gap-3">
                <SentimentBadge sentiment={sentimentLabel} />
                <span className="text-sm text-slate-600">Score: {profile?.sentiment_score?.toFixed(3) || 'N/A'}</span>
              </div>
              {profile?.sentiment_score != null && (
                <div className="mt-2 w-full bg-slate-100 rounded-full h-3">
                  <div className="h-3 rounded-full transition-all" style={{
                    width: `${((profile.sentiment_score + 1) / 2) * 100}%`,
                    background: profile.sentiment_score > 0.05 ? '#10B981' : profile.sentiment_score < -0.05 ? '#EF4444' : '#F59E0B'
                  }}></div>
                </div>
              )}
            </div>
            <div>
              <p className="text-sm text-slate-500 mb-2">ML Engagement Prediction</p>
              <div className="flex items-center gap-3">
                <StatusBadge status={(profile?.engagement_prediction || 'N/A').toLowerCase()} />
                <span className="text-sm text-slate-400">Based on multi-input DNN model</span>
              </div>
            </div>
            <div className="p-4 bg-purple-50 rounded-lg">
              <p className="text-sm font-medium text-purple-900 mb-1">What does this mean?</p>
              <p className="text-xs text-purple-700">Your sentiment score and engagement prediction are generated by our two-stage ML pipeline. Positive sentiment and High engagement predictions help you rank higher in company searches.</p>
            </div>
          </div>
        </div>
      </div>

      {/* Sponsorship Requests */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 mt-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-slate-900">Sponsorship Requests</h2>
          <Link to="/sponsorship-requests" className="text-sm text-[#6C2BD9] hover:underline">View all</Link>
        </div>
        {requests.length === 0 ? (
          <div className="text-center py-8 text-slate-400">
            <Briefcase className="w-10 h-10 mx-auto mb-2 opacity-50" />
            <p>No sponsorship requests yet</p>
            <p className="text-sm mt-1">Companies will reach out when they find your profile</p>
          </div>
        ) : (
          <div className="space-y-3">
            {requests.slice(0, 5).map(r => (
              <div key={r.id} className="flex items-center justify-between p-3 rounded-lg hover:bg-slate-50 transition-colors">
                <div>
                  <p className="font-medium text-slate-900 text-sm">{r.company_name || 'Company'}</p>
                  <p className="text-xs text-slate-400">{r.campaign_title || 'Campaign'} · {r.message?.slice(0, 60) || 'No message'}</p>
                </div>
                <StatusBadge status={r.status} />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default InfluencerDashboard;

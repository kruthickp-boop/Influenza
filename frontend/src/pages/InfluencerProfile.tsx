import React, { useState, useEffect } from 'react';
import { useParams, useSearchParams } from 'react-router-dom';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import LoadingSpinner from '../components/LoadingSpinner';
import SentimentBadge from '../components/SentimentBadge';
import StatusBadge from '../components/StatusBadge';
import StatCard from '../components/StatCard';
import { Send, Users, ThumbsUp, MessageCircle, TrendingUp } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const InfluencerProfile: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [searchParams] = useSearchParams();
  const type = searchParams.get('type') || 'registered';
  const [profile, setProfile] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [showRequestModal, setShowRequestModal] = useState(false);
  const [campaigns, setCampaigns] = useState<any[]>([]);
  const [selectedCampaign, setSelectedCampaign] = useState('');
  const [reqMessage, setReqMessage] = useState('');
  const [sending, setSending] = useState(false);
  const [sentSuccess, setSentSuccess] = useState(false);
  const { user } = useAuth();

  useEffect(() => {
    const fetchProfile = async () => {
      setLoading(true);
      try {
        const res = await api.get(`/api/influencers/${id}`, { params: { type } });
        setProfile(res.data);
      } catch (err) { console.error(err); }
      finally { setLoading(false); }
    };
    fetchProfile();
  }, [id, type]);

  useEffect(() => {
    if (user?.role === 'company') {
      api.get('/api/campaigns').then(res => setCampaigns(res.data.campaigns || [])).catch(() => {});
    }
  }, [user]);

  const handleSendRequest = async () => {
    if (!selectedCampaign) return;
    setSending(true);
    try {
      await api.post('/api/sponsorships', {
        campaign_id: parseInt(selectedCampaign), influencer_id: parseInt(id!), message: reqMessage
      });
      setSentSuccess(true);
      setTimeout(() => { setShowRequestModal(false); setSentSuccess(false); }, 2000);
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to send request');
    } finally { setSending(false); }
  };

  if (loading) return <LoadingSpinner />;
  if (!profile) return <div className="text-center py-20 text-slate-400">Influencer not found</div>;

  const engagementData = [
    { name: 'Likes', value: profile.avg_likes || 0 },
    { name: 'Comments', value: profile.avg_comments || 0 },
    { name: 'Shares', value: profile.avg_shares || 0 },
    { name: 'Saves', value: profile.avg_saves || 0 },
    { name: 'Views', value: profile.avg_views || 0 },
  ].filter(d => d.value > 0);

  const sentimentLabel = profile.sentiment || (profile.sentiment_score > 0.05 ? 'Positive' : profile.sentiment_score < -0.05 ? 'Negative' : 'Neutral');
  const engPrediction = profile.engagement_prediction || profile.performance_label || 'N/A';

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="bg-gradient-to-r from-[#6C2BD9] to-[#14B8A6] rounded-2xl p-8 text-white mb-8">
        <div className="flex flex-col md:flex-row items-start md:items-center gap-6">
          <div className="w-20 h-20 rounded-full bg-white/20 flex items-center justify-center text-3xl font-bold">
            {(profile.name || profile.username || 'U')[0].toUpperCase()}
          </div>
          <div className="flex-1">
            <h1 className="text-3xl font-bold">{profile.name || profile.username || `Influencer #${id}`}</h1>
            <div className="flex flex-wrap gap-3 mt-2">
              {(profile.niche || profile.content_category) && (
                <span className="px-3 py-1 bg-white/20 rounded-full text-sm">{profile.niche || profile.content_category}</span>
              )}
              <span className="px-3 py-1 bg-white/20 rounded-full text-sm">{profile.platform || 'Instagram'}</span>
              {profile.influencer_tier && <span className="px-3 py-1 bg-white/20 rounded-full text-sm">{profile.influencer_tier}</span>}
            </div>
          </div>
          {user?.role === 'company' && type === 'registered' && (
            <button onClick={() => setShowRequestModal(true)} className="flex items-center gap-2 px-6 py-3 bg-white text-[#6C2BD9] rounded-xl font-semibold hover:bg-slate-100 transition-colors">
              <Send className="w-5 h-5" /> Send Request
            </button>
          )}
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard icon={Users} label="Followers" value={(profile.followers || 0).toLocaleString()} />
        <StatCard icon={ThumbsUp} label="Avg Likes" value={Math.round(profile.avg_likes || 0).toLocaleString()} iconColor="text-pink-500" iconBgColor="bg-pink-100" />
        <StatCard icon={MessageCircle} label="Avg Comments" value={Math.round(profile.avg_comments || 0).toLocaleString()} iconColor="text-blue-500" iconBgColor="bg-blue-100" />
        <StatCard icon={TrendingUp} label="Engagement Rate" value={`${(profile.engagement_rate || 0).toFixed(2)}%`} iconColor="text-teal-500" iconBgColor="bg-teal-100" />
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        {/* Sentiment Analysis */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">Sentiment Analysis</h3>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-slate-500">Sentiment Label</span>
              <SentimentBadge sentiment={sentimentLabel} />
            </div>
            <div>
              <div className="flex justify-between text-sm mb-1">
                <span className="text-slate-500">Sentiment Score</span>
                <span className="font-medium">{profile.sentiment_score != null ? profile.sentiment_score.toFixed(3) : 'N/A'}</span>
              </div>
              {profile.sentiment_score != null && (
                <div className="w-full bg-slate-100 rounded-full h-3">
                  <div className="h-3 rounded-full transition-all" style={{
                    width: `${((profile.sentiment_score + 1) / 2) * 100}%`,
                    background: profile.sentiment_score > 0.05 ? '#10B981' : profile.sentiment_score < -0.05 ? '#EF4444' : '#F59E0B'
                  }}></div>
                </div>
              )}
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-slate-500">Engagement Prediction (ML)</span>
              <StatusBadge status={engPrediction.toLowerCase()} />
            </div>
            <p className="text-xs text-slate-400 mt-2">Sentiment derived from VADER + MLP model. Engagement predicted by multi-input DNN.</p>
          </div>
        </div>

        {/* Engagement Chart */}
        <div className="bg-white rounded-xl border border-slate-200 p-6">
          <h3 className="text-lg font-semibold text-slate-900 mb-4">Engagement Metrics</h3>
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
            <div className="h-[250px] flex items-center justify-center text-slate-400 text-sm">No engagement data available</div>
          )}
        </div>
      </div>

      {/* Bio */}
      {profile.bio && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mt-8">
          <h3 className="text-lg font-semibold text-slate-900 mb-2">About</h3>
          <p className="text-slate-600">{profile.bio}</p>
        </div>
      )}

      {/* Request Modal */}
      {showRequestModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-2xl p-8 w-full max-w-md">
            {sentSuccess ? (
              <div className="text-center py-8">
                <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Send className="w-8 h-8 text-green-600" />
                </div>
                <h3 className="text-xl font-bold text-slate-900">Request Sent!</h3>
              </div>
            ) : (
              <>
                <h3 className="text-xl font-bold text-slate-900 mb-4">Send Sponsorship Request</h3>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">Select Campaign</label>
                    <select value={selectedCampaign} onChange={e => setSelectedCampaign(e.target.value)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm">
                      <option value="">Choose a campaign...</option>
                      {campaigns.map(c => <option key={c.id} value={c.id}>{c.title}</option>)}
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">Message</label>
                    <textarea value={reqMessage} onChange={e => setReqMessage(e.target.value)} rows={3}
                      className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm" placeholder="Tell them why you'd like to collaborate..." />
                  </div>
                  <div className="flex gap-3">
                    <button onClick={handleSendRequest} disabled={sending || !selectedCampaign}
                      className="flex-1 py-2 bg-[#6C2BD9] text-white rounded-lg font-medium disabled:opacity-50 hover:bg-purple-700">{sending ? 'Sending...' : 'Send Request'}</button>
                    <button onClick={() => setShowRequestModal(false)} className="px-4 py-2 border border-slate-200 rounded-lg text-sm text-slate-600 hover:bg-slate-50">Cancel</button>
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default InfluencerProfile;

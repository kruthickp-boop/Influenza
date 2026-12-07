import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';
import InfluencerCard from '../components/InfluencerCard';
import LoadingSpinner from '../components/LoadingSpinner';
import { Heart } from 'lucide-react';

const SavedInfluencers: React.FC = () => {
  const [saved, setSaved] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  const fetchSaved = async () => {
    try {
      const res = await api.get('/api/saved');
      setSaved(res.data.saved || []);
    } catch (err) { console.error(err); }
    finally { setLoading(false); }
  };

  useEffect(() => { fetchSaved(); }, []);

  const handleRemove = async (influencerId: number) => {
    try {
      await api.delete(`/api/saved/${influencerId}`);
      setSaved(prev => prev.filter(s => s.influencer_id !== influencerId));
    } catch {}
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold text-slate-900 mb-2">Saved Influencers</h1>
      <p className="text-slate-500 mb-6">{saved.length} influencers in your shortlist</p>

      {saved.length === 0 ? (
        <div className="text-center py-20 bg-white rounded-xl border border-slate-200">
          <Heart className="w-12 h-12 mx-auto mb-3 text-slate-300" />
          <p className="text-slate-500 mb-2">No saved influencers yet</p>
          <p className="text-sm text-slate-400">Save influencers from the discovery page to build your shortlist</p>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
          {saved.map(s => (
            <InfluencerCard
              key={s.influencer_id}
              influencer={{
                id: s.influencer_id,
                name: s.influencer_name || 'Influencer',
                niche: s.influencer_niche,
                platform: s.influencer_platform,
                followers: s.influencer_followers || 0,
                engagement_rate: s.influencer_engagement_rate || 0,
              }}
              isSaved={true}
              onSave={() => handleRemove(s.influencer_id)}
              onClick={() => navigate(`/influencers/${s.influencer_id}?type=registered`)}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export default SavedInfluencers;

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';
import { useAuth } from '../contexts/AuthContext';
import InfluencerCard from '../components/InfluencerCard';
import LoadingSpinner from '../components/LoadingSpinner';
import { Search, SlidersHorizontal, X } from 'lucide-react';

const NICHES = ['Technology','Fitness','Beauty','Music','Food','Travel','Fashion','Gaming','Business','Health','Sports','Education','Entertainment','Comedy','DIY','Pets'];
const TIERS = ['Nano','Micro','Mid','Macro','Mega'];

interface Influencer {
  id: number; type: string; name: string; username?: string; niche?: string; content_category?: string;
  platform?: string; followers: number; engagement_rate: number; sentiment?: string;
  sentiment_label?: string; sentiment_score?: number; tier?: string; influencer_tier?: string;
  avg_likes?: number; avg_comments?: number;
  engagement_prediction?: string; performance_label?: string;
}

const InfluencerDiscovery: React.FC = () => {
  const [influencers, setInfluencers] = useState<Influencer[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [niche, setNiche] = useState('');
  const [minFollowers, setMinFollowers] = useState('');
  const [maxFollowers, setMaxFollowers] = useState('');
  const [minEngagement, setMinEngagement] = useState('');
  const [sentiment, setSentiment] = useState('');
  const [tier, setTier] = useState('');
  const [sortBy, setSortBy] = useState('followers');
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [showFilters, setShowFilters] = useState(false);
  const [savedIds, setSavedIds] = useState<Set<number>>(new Set());
  const { user } = useAuth();
  const navigate = useNavigate();
  const limit = 12;

  const fetchInfluencers = async () => {
    setLoading(true);
    try {
      const params: any = { page, limit, sort_by: sortBy, sort_order: 'desc' };
      if (search) params.search = search;
      if (niche) params.niche = niche;
      if (minFollowers) params.min_followers = minFollowers;
      if (maxFollowers) params.max_followers = maxFollowers;
      if (minEngagement) params.min_engagement = minEngagement;
      if (sentiment) params.sentiment = sentiment;
      if (tier) params.tier = tier;
      const res = await api.get('/api/influencers', { params });
      setInfluencers(res.data.influencers || []);
      setTotal(res.data.total || 0);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const fetchSaved = async () => {
    if (user?.role !== 'company') return;
    try {
      const res = await api.get('/api/saved');
      const ids = new Set<number>((res.data.saved || []).map((s: any) => s.influencer_id));
      setSavedIds(ids);
    } catch {}
  };

  useEffect(() => { fetchInfluencers(); }, [page, sortBy]);
  useEffect(() => { fetchSaved(); }, []);

  const handleSearch = (e: React.FormEvent) => { e.preventDefault(); setPage(1); fetchInfluencers(); };
  const resetFilters = () => {
    setSearch(''); setNiche(''); setMinFollowers(''); setMaxFollowers('');
    setMinEngagement(''); setSentiment(''); setTier(''); setPage(1);
    setTimeout(fetchInfluencers, 0);
  };

  const handleSave = async (id: number) => {
    try {
      if (savedIds.has(id)) {
        await api.delete(`/api/saved/${id}`);
        setSavedIds(prev => { const n = new Set(prev); n.delete(id); return n; });
      } else {
        await api.post('/api/saved', { influencer_id: id });
        setSavedIds(prev => new Set(prev).add(id));
      }
    } catch {}
  };

  const totalPages = Math.ceil(total / limit);

  return (
    <div className="max-w-7xl mx-auto px-4 py-8">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Discover Influencers</h1>
          <p className="text-slate-500 text-sm">{total} influencers found</p>
        </div>
        <div className="flex gap-3">
          <button onClick={() => setShowFilters(!showFilters)} className="flex items-center gap-2 px-4 py-2 border border-slate-200 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-50">
            <SlidersHorizontal className="w-4 h-4" /> Filters
          </button>
          <select value={sortBy} onChange={e => setSortBy(e.target.value)} className="px-4 py-2 border border-slate-200 rounded-lg text-sm bg-white">
            <option value="followers">Sort: Followers</option>
            <option value="engagement_rate">Sort: Engagement</option>
            <option value="sentiment_score">Sort: Sentiment</option>
          </select>
        </div>
      </div>

      {/* Search */}
      <form onSubmit={handleSearch} className="mb-6">
        <div className="relative">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
          <input type="text" value={search} onChange={e => setSearch(e.target.value)} placeholder="Search by name, niche, or category..."
            className="w-full pl-12 pr-24 py-3 rounded-xl border border-slate-200 focus:ring-2 focus:ring-purple-500 focus:border-transparent outline-none" />
          <button type="submit" className="absolute right-2 top-1/2 -translate-y-1/2 px-5 py-2 bg-[#6C2BD9] text-white rounded-lg text-sm font-medium hover:bg-purple-700">Search</button>
        </div>
      </form>

      {/* Filters */}
      {showFilters && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 mb-6 grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1">Niche</label>
            <select value={niche} onChange={e => setNiche(e.target.value)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm">
              <option value="">All</option>
              {NICHES.map(n => <option key={n} value={n}>{n}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1">Min Followers</label>
            <input type="number" value={minFollowers} onChange={e => setMinFollowers(e.target.value)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm" placeholder="0" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1">Max Followers</label>
            <input type="number" value={maxFollowers} onChange={e => setMaxFollowers(e.target.value)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm" placeholder="Any" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1">Min Engagement %</label>
            <input type="number" step="0.1" value={minEngagement} onChange={e => setMinEngagement(e.target.value)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm" placeholder="0" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1">Sentiment</label>
            <select value={sentiment} onChange={e => setSentiment(e.target.value)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm">
              <option value="">All</option>
              <option value="Positive">Positive</option>
              <option value="Neutral">Neutral</option>
              <option value="Negative">Negative</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1">Tier</label>
            <select value={tier} onChange={e => setTier(e.target.value)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm">
              <option value="">All</option>
              {TIERS.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <div className="flex items-end gap-2 col-span-2">
            <button onClick={() => { setPage(1); fetchInfluencers(); }} className="px-4 py-2 bg-[#6C2BD9] text-white rounded-lg text-sm font-medium hover:bg-purple-700">Apply</button>
            <button onClick={resetFilters} className="px-4 py-2 border border-slate-200 rounded-lg text-sm font-medium text-slate-600 hover:bg-slate-50 flex items-center gap-1">
              <X className="w-4 h-4" /> Reset
            </button>
          </div>
        </div>
      )}

      {/* Grid */}
      {loading ? <LoadingSpinner /> : influencers.length === 0 ? (
        <div className="text-center py-20">
          <p className="text-slate-400 text-lg mb-2">No influencers found</p>
          <p className="text-slate-400 text-sm">Try adjusting your filters or search terms</p>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
          {influencers.map(inf => (
            <InfluencerCard key={`${inf.type}-${inf.id}`}
              influencer={{
                id: inf.id,
                name: inf.name || inf.username || `Creator #${inf.id}`,
                niche: inf.niche || inf.content_category,
                platform: inf.platform,
                followers: inf.followers,
                engagement_rate: inf.engagement_rate,
                sentiment_label: inf.sentiment_label || inf.sentiment,
                sentiment_score: inf.sentiment_score,
                tier: inf.tier || inf.influencer_tier,
              }}
              onSave={user?.role === 'company' ? () => handleSave(inf.id) : undefined}
              isSaved={savedIds.has(inf.id)}
              onClick={() => navigate(`/influencers/${inf.id}?type=${inf.type}`)} />
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex justify-center gap-2 mt-8">
          <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}
            className="px-4 py-2 border border-slate-200 rounded-lg text-sm disabled:opacity-50 hover:bg-slate-50">Previous</button>
          <span className="px-4 py-2 text-sm text-slate-600">Page {page} of {totalPages}</span>
          <button onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page === totalPages}
            className="px-4 py-2 border border-slate-200 rounded-lg text-sm disabled:opacity-50 hover:bg-slate-50">Next</button>
        </div>
      )}
    </div>
  );
};

export default InfluencerDiscovery;

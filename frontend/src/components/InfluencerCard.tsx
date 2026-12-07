import React from 'react';
import { Heart, ExternalLink, Users } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import SentimentBadge from './SentimentBadge';

export interface InfluencerData {
  id: number;
  name: string;
  email?: string;
  niche?: string;
  platform?: string;
  followers?: number;
  engagement_rate?: number;
  sentiment_label?: string;
  sentiment_score?: number;
  tier?: string;
  bio?: string;
  avatar?: string;
}

interface InfluencerCardProps {
  influencer: InfluencerData;
  isSaved?: boolean;
  onSave?: (id: number) => void;
  onRemove?: (id: number) => void;
  showSave?: boolean;
  onClick?: () => void;
}

const tierColors: Record<string, string> = {
  nano: 'bg-slate-100 text-slate-600',
  micro: 'bg-blue-100 text-blue-700',
  mid: 'bg-purple-100 text-purple-700',
  'mid-tier': 'bg-purple-100 text-purple-700',
  macro: 'bg-orange-100 text-orange-700',
  mega: 'bg-red-100 text-red-700',
};

const nicheColors: Record<string, string> = {
  technology: 'bg-blue-100 text-blue-700',
  fitness: 'bg-emerald-100 text-emerald-700',
  beauty: 'bg-pink-100 text-pink-700',
  music: 'bg-violet-100 text-violet-700',
  food: 'bg-orange-100 text-orange-700',
  travel: 'bg-teal-100 text-teal-700',
  fashion: 'bg-rose-100 text-rose-700',
  gaming: 'bg-indigo-100 text-indigo-700',
  business: 'bg-slate-100 text-slate-700',
  health: 'bg-lime-100 text-lime-700',
  sports: 'bg-amber-100 text-amber-700',
  education: 'bg-cyan-100 text-cyan-700',
  entertainment: 'bg-fuchsia-100 text-fuchsia-700',
};

function formatFollowers(count: number | undefined): string {
  if (!count) return '0';
  if (count >= 1_000_000) return (count / 1_000_000).toFixed(1) + 'M';
  if (count >= 1_000) return (count / 1_000).toFixed(1) + 'K';
  return count.toString();
}

function getInitials(name: string): string {
  return name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);
}

const gradients = [
  'from-purple-500 to-indigo-500',
  'from-teal-500 to-cyan-500',
  'from-rose-500 to-pink-500',
  'from-amber-500 to-orange-500',
  'from-emerald-500 to-green-500',
  'from-blue-500 to-violet-500',
];

const InfluencerCard: React.FC<InfluencerCardProps> = ({
  influencer,
  isSaved = false,
  onSave,
  onRemove,
  showSave = true,
  onClick,
}) => {
  const navigate = useNavigate();
  const gradient = gradients[influencer.id % gradients.length];
  const nicheColor = nicheColors[influencer.niche?.toLowerCase() || ''] || 'bg-slate-100 text-slate-600';
  const tierColor = tierColors[influencer.tier?.toLowerCase() || ''] || 'bg-slate-100 text-slate-600';

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-100 p-5 hover:shadow-lg transition-all duration-200 group relative">
      {showSave && (
        <button
          onClick={(e) => {
            e.stopPropagation();
            if (isSaved && onRemove) {
              onRemove(influencer.id);
            } else if (onSave) {
              onSave(influencer.id);
            }
          }}
          className="absolute top-4 right-4 p-2 rounded-full hover:bg-slate-100 transition-colors z-10"
          title={isSaved ? 'Remove from saved' : 'Save influencer'}
        >
          <Heart
            className={`w-5 h-5 ${
              isSaved ? 'fill-red-500 text-red-500' : 'text-slate-300 group-hover:text-slate-400'
            }`}
          />
        </button>
      )}

      <div
        className="cursor-pointer"
        onClick={() => onClick ? onClick() : navigate(`/influencers/${influencer.id}`)}
      >
        <div className="flex items-center gap-4 mb-4">
          <div
            className={`w-14 h-14 rounded-full bg-gradient-to-br ${gradient} flex items-center justify-center text-white font-bold text-lg shrink-0`}
          >
            {getInitials(influencer.name)}
          </div>
          <div className="min-w-0">
            <h3 className="font-semibold text-slate-900 truncate group-hover:text-[#6C2BD9] transition-colors">
              {influencer.name}
            </h3>
            {influencer.platform && (
              <p className="text-sm text-slate-500 capitalize">{influencer.platform}</p>
            )}
          </div>
        </div>

        <div className="flex flex-wrap gap-2 mb-4">
          {influencer.niche && (
            <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium ${nicheColor}`}>
              {influencer.niche}
            </span>
          )}
          {influencer.tier && (
            <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium capitalize ${tierColor}`}>
              {influencer.tier}
            </span>
          )}
        </div>

        <div className="grid grid-cols-2 gap-3 mb-4">
          <div className="bg-slate-50 rounded-lg p-3 text-center">
            <div className="flex items-center justify-center gap-1 mb-1">
              <Users className="w-3.5 h-3.5 text-slate-400" />
              <span className="text-xs text-slate-500">Followers</span>
            </div>
            <p className="text-sm font-bold text-slate-900">
              {formatFollowers(influencer.followers)}
            </p>
          </div>
          <div className="bg-slate-50 rounded-lg p-3 text-center">
            <div className="flex items-center justify-center gap-1 mb-1">
              <ExternalLink className="w-3.5 h-3.5 text-slate-400" />
              <span className="text-xs text-slate-500">Engagement</span>
            </div>
            <p className="text-sm font-bold text-slate-900">
              {influencer.engagement_rate !== undefined
                ? influencer.engagement_rate.toFixed(2) + '%'
                : 'N/A'}
            </p>
          </div>
        </div>

        {influencer.sentiment_label && (
          <div className="flex items-center justify-between">
            <SentimentBadge
              sentiment={influencer.sentiment_label}
              score={influencer.sentiment_score}
            />
          </div>
        )}
      </div>
    </div>
  );
};

export default InfluencerCard;

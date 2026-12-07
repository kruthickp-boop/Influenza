import React from 'react';

interface SentimentBadgeProps {
  sentiment: string;
  score?: number;
}

const SentimentBadge: React.FC<SentimentBadgeProps> = ({ sentiment, score }) => {
  const normalized = sentiment?.toLowerCase() || 'neutral';

  let bgColor = 'bg-yellow-100';
  let textColor = 'text-yellow-700';
  let dotColor = 'bg-yellow-500';
  let label = 'Neutral';

  if (normalized === 'positive') {
    bgColor = 'bg-emerald-100';
    textColor = 'text-emerald-700';
    dotColor = 'bg-emerald-500';
    label = 'Positive';
  } else if (normalized === 'negative') {
    bgColor = 'bg-red-100';
    textColor = 'text-red-700';
    dotColor = 'bg-red-500';
    label = 'Negative';
  }

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold ${bgColor} ${textColor}`}
    >
      <span className={`w-2 h-2 rounded-full ${dotColor}`}></span>
      {label}
      {score !== undefined && <span className="ml-0.5">({(score * 100).toFixed(0)}%)</span>}
    </span>
  );
};

export default SentimentBadge;

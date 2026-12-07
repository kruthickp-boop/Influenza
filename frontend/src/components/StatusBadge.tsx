import React from 'react';

interface StatusBadgeProps {
  status: string;
}

const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const normalized = status?.toLowerCase() || '';

  let bgColor = 'bg-slate-100';
  let textColor = 'text-slate-700';

  switch (normalized) {
    case 'pending':
      bgColor = 'bg-yellow-100';
      textColor = 'text-yellow-700';
      break;
    case 'accepted':
    case 'approved':
    case 'active':
      bgColor = 'bg-emerald-100';
      textColor = 'text-emerald-700';
      break;
    case 'rejected':
    case 'declined':
    case 'cancelled':
      bgColor = 'bg-red-100';
      textColor = 'text-red-700';
      break;
    case 'completed':
    case 'done':
      bgColor = 'bg-blue-100';
      textColor = 'text-blue-700';
      break;
    case 'in_progress':
    case 'in progress':
      bgColor = 'bg-purple-100';
      textColor = 'text-purple-700';
      break;
    case 'draft':
      bgColor = 'bg-slate-100';
      textColor = 'text-slate-600';
      break;
    case 'high':
    case 'viral':
      bgColor = 'bg-emerald-100';
      textColor = 'text-emerald-700';
      break;
    case 'medium':
      bgColor = 'bg-yellow-100';
      textColor = 'text-yellow-700';
      break;
    case 'low':
      bgColor = 'bg-red-100';
      textColor = 'text-red-700';
      break;
    case 'paused':
      bgColor = 'bg-orange-100';
      textColor = 'text-orange-700';
      break;
    default:
      break;
  }

  return (
    <span
      className={`inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold capitalize ${bgColor} ${textColor}`}
    >
      {status}
    </span>
  );
};

export default StatusBadge;

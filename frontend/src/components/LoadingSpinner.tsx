import React from 'react';
import { Loader2 } from 'lucide-react';

interface LoadingSpinnerProps {
  message?: string;
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ message = 'Loading...' }) => {
  return (
    <div className="flex flex-col items-center justify-center min-h-[400px] w-full">
      <Loader2 className="w-10 h-10 text-[#6C2BD9] animate-spin mb-4" />
      <p className="text-slate-400 text-sm font-medium">{message}</p>
    </div>
  );
};

export default LoadingSpinner;

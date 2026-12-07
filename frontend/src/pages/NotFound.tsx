import React from 'react';
import { Link } from 'react-router-dom';
import { Home } from 'lucide-react';

const NotFound: React.FC = () => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-50 px-4">
      <div className="text-center">
        <div className="text-8xl font-black text-purple-200 mb-4">404</div>
        <h1 className="text-2xl font-bold text-slate-900 mb-2">Page Not Found</h1>
        <p className="text-slate-500 mb-8 max-w-md">The page you're looking for doesn't exist or has been moved.</p>
        <Link to="/" className="inline-flex items-center gap-2 px-6 py-3 bg-[#6C2BD9] text-white rounded-xl font-semibold hover:bg-purple-700 transition-colors">
          <Home className="w-5 h-5" /> Go Home
        </Link>
      </div>
    </div>
  );
};

export default NotFound;

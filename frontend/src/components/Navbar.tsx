import React, { useState, useRef, useEffect } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import {
  Menu,
  X,
  Bell,
  Settings,
  LogOut,
  ChevronDown,
  LayoutDashboard,
  Search,
  Megaphone,
  Handshake,
  Heart,
  BarChart3,
  Users,
  Bug,
} from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import api from '../api';

interface NavLink {
  label: string;
  path: string;
  icon: React.ReactNode;
}

const Navbar: React.FC = () => {
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (isAuthenticated) {
      api
        .get('/api/notifications', { params: { unread_only: true } })
        .then((res) => {
          const data = Array.isArray(res.data) ? res.data : res.data.notifications || [];
          setUnreadCount(data.length);
        })
        .catch(() => {});
    }
  }, [isAuthenticated, location.pathname]);

  useEffect(() => {
    const handleClick = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setDropdownOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/');
    setDropdownOpen(false);
    setMobileOpen(false);
  };

  const getNavLinks = (): NavLink[] => {
    if (!user) return [];
    switch (user.role) {
      case 'influencer':
        return [
          { label: 'Dashboard', path: '/influencer/dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
          { label: 'Campaigns', path: '/campaigns', icon: <Megaphone className="w-4 h-4" /> },
          { label: 'Requests', path: '/sponsorship-requests', icon: <Handshake className="w-4 h-4" /> },
          { label: 'Analytics', path: '/analytics', icon: <BarChart3 className="w-4 h-4" /> },
        ];
      case 'company':
        return [
          { label: 'Dashboard', path: '/company/dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
          { label: 'Discover', path: '/discover', icon: <Search className="w-4 h-4" /> },
          { label: 'Campaigns', path: '/campaigns', icon: <Megaphone className="w-4 h-4" /> },
          { label: 'Requests', path: '/sponsorship-requests', icon: <Handshake className="w-4 h-4" /> },
          { label: 'Saved', path: '/saved', icon: <Heart className="w-4 h-4" /> },
          { label: 'Analytics', path: '/analytics', icon: <BarChart3 className="w-4 h-4" /> },
        ];
      case 'admin':
        return [
          { label: 'Dashboard', path: '/admin', icon: <LayoutDashboard className="w-4 h-4" /> },
          { label: 'Users', path: '/admin', icon: <Users className="w-4 h-4" /> },
          { label: 'Analytics', path: '/analytics', icon: <BarChart3 className="w-4 h-4" /> },
        ];
      default:
        return [];
    }
  };

  const navLinks = getNavLinks();
  const isActive = (path: string) => location.pathname === path;

  if (!isAuthenticated) return null;

  return (
    <nav className="bg-[#0F172A] border-b border-slate-800 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2 shrink-0">
            <Bug className="w-7 h-7 text-[#6C2BD9]" />
            <span className="text-xl font-bold bg-gradient-to-r from-[#6C2BD9] to-[#14B8A6] bg-clip-text text-transparent">
              INFLUENZA
            </span>
          </Link>

          {/* Desktop Nav */}
          <div className="hidden md:flex items-center gap-1">
            {navLinks.map((link) => (
              <Link
                key={link.path + link.label}
                to={link.path}
                className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  isActive(link.path)
                    ? 'bg-[#6C2BD9]/20 text-[#6C2BD9]'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`}
              >
                {link.icon}
                {link.label}
              </Link>
            ))}
          </div>

          {/* Right side */}
          <div className="flex items-center gap-3">
            {/* Notification Bell */}
            <Link
              to="/notifications"
              className="relative p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
            >
              <Bell className="w-5 h-5" />
              {unreadCount > 0 && (
                <span className="absolute -top-0.5 -right-0.5 w-5 h-5 bg-red-500 text-white text-[10px] font-bold rounded-full flex items-center justify-center">
                  {unreadCount > 9 ? '9+' : unreadCount}
                </span>
              )}
            </Link>

            {/* User Dropdown */}
            <div className="relative" ref={dropdownRef}>
              <button
                onClick={() => setDropdownOpen(!dropdownOpen)}
                className="flex items-center gap-2 p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
              >
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-[#6C2BD9] to-[#14B8A6] flex items-center justify-center text-white text-xs font-bold">
                  {user?.name?.charAt(0).toUpperCase() || 'U'}
                </div>
                <span className="hidden sm:block text-sm font-medium text-slate-300 max-w-[120px] truncate">
                  {user?.name}
                </span>
                <ChevronDown className="w-4 h-4 hidden sm:block" />
              </button>

              {dropdownOpen && (
                <div className="absolute right-0 mt-2 w-56 bg-white rounded-xl shadow-xl border border-slate-100 py-2 z-50">
                  <div className="px-4 py-2 border-b border-slate-100">
                    <p className="text-sm font-semibold text-slate-900">{user?.name}</p>
                    <p className="text-xs text-slate-500">{user?.email}</p>
                    <p className="text-xs text-[#6C2BD9] font-medium capitalize mt-0.5">{user?.role}</p>
                  </div>
                  <Link
                    to="/settings"
                    onClick={() => setDropdownOpen(false)}
                    className="flex items-center gap-3 px-4 py-2.5 text-sm text-slate-700 hover:bg-slate-50 transition-colors"
                  >
                    <Settings className="w-4 h-4" />
                    Settings
                  </Link>
                  <button
                    onClick={handleLogout}
                    className="flex items-center gap-3 px-4 py-2.5 text-sm text-red-600 hover:bg-red-50 transition-colors w-full text-left"
                  >
                    <LogOut className="w-4 h-4" />
                    Logout
                  </button>
                </div>
              )}
            </div>

            {/* Mobile menu button */}
            <button
              className="md:hidden p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800"
              onClick={() => setMobileOpen(!mobileOpen)}
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Nav */}
        {mobileOpen && (
          <div className="md:hidden border-t border-slate-800 py-3 space-y-1">
            {navLinks.map((link) => (
              <Link
                key={link.path + link.label}
                to={link.path}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  isActive(link.path)
                    ? 'bg-[#6C2BD9]/20 text-[#6C2BD9]'
                    : 'text-slate-400 hover:text-white hover:bg-slate-800'
                }`}
              >
                {link.icon}
                {link.label}
              </Link>
            ))}
            <Link
              to="/notifications"
              onClick={() => setMobileOpen(false)}
              className="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-slate-400 hover:text-white hover:bg-slate-800"
            >
              <Bell className="w-4 h-4" />
              Notifications
              {unreadCount > 0 && (
                <span className="ml-auto bg-red-500 text-white text-xs font-bold px-2 py-0.5 rounded-full">
                  {unreadCount}
                </span>
              )}
            </Link>
          </div>
        )}
      </div>
    </nav>
  );
};

export default Navbar;

import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const Header = () => {
  const location = useLocation();
  
  const navItems = [
    { path: '/', label: 'Home' },
    { path: '/battle', label: 'Battle' },
    { path: '/leaderboard', label: 'Leaderboard' },
    { path: '/statistics', label: 'Statistics' },
    { path: '/about', label: 'About' },
  ];

  return (
    <header className="bg-[#0a0a0a] border-b border-[#1a1a2e]">
      <div className="max-w-7xl mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gradient-to-br from-[#667eea] to-[#764ba2] rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">PA</span>
            </div>
            <span className="text-white font-bold text-xl">PromptArena</span>
          </Link>

          {/* Navigation */}
          <nav className="flex items-center gap-8">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`text-sm transition-colors ${
                  location.pathname === item.path
                    ? 'text-white'
                    : 'text-[#6c7293] hover:text-white'
                }`}
              >
                {item.label}
              </Link>
            ))}
            <button className="px-5 py-2 bg-[#1a1a2e] text-white text-sm rounded-lg border border-[#2d3561] hover:bg-[#2d3561] transition-colors">
              Sign In
            </button>
          </nav>
        </div>
      </div>
    </header>
  );
};

export default Header;

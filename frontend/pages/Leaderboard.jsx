import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import Loader from '../components/Loader';

const Leaderboard = () => {
  const [loading, setLoading] = useState(true);
  
  // Mock data matching the screenshot
  const leaderboardData = [
    { rank: 1, name: 'QuantumCoder', score: 2450, wins: 42, winRate: 84, initials: 'QU', color: 'bg-[#f59e0b]' },
    { rank: 2, name: 'PromptMaster', score: 2380, wins: 38, winRate: 79, initials: 'PR', color: 'bg-[#64748b]' },
    { rank: 3, name: 'AIGuru', score: 2290, wins: 35, winRate: 78, initials: 'AI', color: 'bg-[#f97316]' },
    { rank: 4, name: 'CodeWizard', score: 2150, wins: 32, winRate: 76, initials: 'CO', color: 'bg-[#3b82f6]' },
    { rank: 5, name: 'NeuralNinja', score: 2080, wins: 30, winRate: 75, initials: 'NE', color: 'bg-[#3b82f6]' },
    { rank: 6, name: 'ByteBattler', score: 1950, wins: 28, winRate: 74, initials: 'BY', color: 'bg-[#3b82f6]' },
    { rank: 7, name: 'PixelPioneer', score: 1820, wins: 25, winRate: 71, initials: 'PI', color: 'bg-[#3b82f6]' },
  ];
  
  useEffect(() => {
    // Simulate loading
    setTimeout(() => setLoading(false), 500);
  }, []);
  
  const getRankBadge = (rank) => {
    if (rank === 1) return (
      <div className="w-8 h-8 bg-[#fbbf24] rounded-full flex items-center justify-center">
        <span className="text-black font-bold text-sm">1</span>
      </div>
    );
    if (rank === 2) return (
      <div className="w-8 h-8 bg-[#94a3b8] rounded-full flex items-center justify-center">
        <span className="text-black font-bold text-sm">2</span>
      </div>
    );
    if (rank === 3) return (
      <div className="w-8 h-8 bg-[#f97316] rounded-full flex items-center justify-center">
        <span className="text-black font-bold text-sm">3</span>
      </div>
    );
    return (
      <div className="w-8 h-8 bg-[#1e293b] rounded-full flex items-center justify-center">
        <span className="text-[#64748b] font-bold text-sm">{rank}</span>
      </div>
    );
  };
  
  if (loading) {
    return (
      <div className="min-h-screen bg-[#0a0a0a] flex items-center justify-center">
        <Loader size="large" text="Loading leaderboard..." />
      </div>
    );
  }
  
  return (
    <div className="min-h-screen bg-[#0a0a0a] px-6 py-12">
      <div className="max-w-5xl mx-auto">
        {/* Header */}
        <div className="text-center mb-10">
          <h1 className="text-4xl font-bold text-white mb-2">Global Leaderboard</h1>
          <p className="text-[#64748b]">Top prompt engineers from around the world</p>
        </div>
        
        {/* Leaderboard Table */}
        <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="border-b border-[#1e293b]">
                <th className="text-left p-4 text-[#64748b] text-sm font-medium">Rank</th>
                <th className="text-left p-4 text-[#64748b] text-sm font-medium">Player</th>
                <th className="text-left p-4 text-[#64748b] text-sm font-medium">Score</th>
                <th className="text-left p-4 text-[#64748b] text-sm font-medium">Wins</th>
                <th className="text-left p-4 text-[#64748b] text-sm font-medium">Win Rate</th>
              </tr>
            </thead>
            <tbody>
              {leaderboardData.map((player) => (
                <tr 
                  key={player.rank}
                  className="border-b border-[#1e293b] last:border-0 hover:bg-[#1a1f2e] transition-colors"
                >
                  <td className="p-4">
                    {getRankBadge(player.rank)}
                  </td>
                  <td className="p-4">
                    <div className="flex items-center gap-3">
                      <div className={`w-8 h-8 ${player.color} rounded-full flex items-center justify-center`}>
                        <span className="text-white text-xs font-bold">{player.initials}</span>
                      </div>
                      <span className="text-white font-medium">{player.name}</span>
                    </div>
                  </td>
                  <td className="p-4">
                    <span className="text-[#8b5cf6] font-bold">{player.score.toLocaleString()}</span>
                  </td>
                  <td className="p-4">
                    <span className="text-[#10b981] font-medium">{player.wins}</span>
                  </td>
                  <td className="p-4">
                    <div className="flex items-center gap-3">
                      <div className="w-24 h-2 bg-[#1e293b] rounded-full overflow-hidden">
                        <div 
                          className="h-full bg-[#10b981] rounded-full"
                          style={{ width: `${player.winRate}%` }}
                        />
                      </div>
                      <span className="text-[#64748b] text-sm">{player.winRate}%</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Leaderboard;

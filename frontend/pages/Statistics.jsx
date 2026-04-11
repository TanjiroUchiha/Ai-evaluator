import React, { useState, useEffect } from 'react';
import { getLeaderboard, getSystemStats } from '../services/api';

const Statistics = () => {
  const [leaderboard, setLeaderboard] = useState([]);
  const [stats, setStats] = useState({
    totalBattles: 0,
    totalUsers: 0,
    avgScore: 0,
    topScore: 0
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      
      // Load leaderboard
      const leaderboardData = await getLeaderboard();
      if (leaderboardData.leaderboard) {
        setLeaderboard(leaderboardData.leaderboard);
      }

      // Load system stats
      const statsData = await getSystemStats();
      if (statsData) {
        setStats({
          totalBattles: statsData.total_battles || 0,
          totalUsers: statsData.total_users || 0,
          avgScore: statsData.avg_score || 0,
          topScore: statsData.top_score || 0
        });
      }
    } catch (error) {
      console.error('Failed to load statistics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-[#0a0a0a] flex items-center justify-center">
        <div className="text-white">Loading statistics...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0a0a0a] px-6 py-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-white mb-4">Statistics</h1>
          <p className="text-[#64748b] text-lg">Battle performance and platform metrics</p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
            <div className="text-[#64748b] text-sm font-medium mb-2">Total Battles</div>
            <div className="text-3xl font-bold text-white">{stats.totalBattles}</div>
          </div>
          <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
            <div className="text-[#64748b] text-sm font-medium mb-2">Total Users</div>
            <div className="text-3xl font-bold text-white">{stats.totalUsers}</div>
          </div>
          <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
            <div className="text-[#64748b] text-sm font-medium mb-2">Average Score</div>
            <div className="text-3xl font-bold text-white">{stats.avgScore}</div>
          </div>
          <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
            <div className="text-[#64748b] text-sm font-medium mb-2">Top Score</div>
            <div className="text-3xl font-bold text-white">{stats.topScore}</div>
          </div>
        </div>

        {/* Leaderboard */}
        <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-8">
          <h2 className="text-2xl font-bold text-white mb-6">Leaderboard</h2>
          
          {leaderboard.length > 0 ? (
            <div className="space-y-4">
              {leaderboard.map((user, index) => (
                <div key={index} className="flex items-center justify-between p-4 bg-[#1e293b] rounded-lg">
                  <div className="flex items-center gap-4">
                    <div className="text-white font-bold text-lg">#{index + 1}</div>
                    <div>
                      <div className="text-white font-medium">{user.name}</div>
                      <div className="text-[#64748b] text-sm">{user.wins} wins</div>
                    </div>
                  </div>
                  <div className="text-white font-bold text-xl">{user.score}</div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <p className="text-[#64748b]">No battles fought yet</p>
            </div>
          )}
        </div>

        {/* Back Button */}
        <div className="mt-8 text-center">
          <button
            onClick={() => window.location.href = '/'}
            className="px-6 py-3 bg-[#3b82f6] text-white font-semibold rounded-lg hover:bg-[#2563eb] transition-colors"
          >
            Back to Home
          </button>
        </div>
      </div>
    </div>
  );
};

export default Statistics;

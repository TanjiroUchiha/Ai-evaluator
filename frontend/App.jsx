import React from 'react';
import { Routes, Route, useLocation } from 'react-router-dom';
import Landing from './pages/Landing';
import BattleArena from './components/BattleArena';
import Leaderboard from './pages/Leaderboard';
import SignIn from './pages/SignIn';
import Statistics from './pages/Statistics';
import Header from './components/Header';

function App() {
  const location = useLocation();
  
  // Don't show header on battle page since it has its own
  const showHeader = location.pathname !== '/battle';

  return (
    <div className="min-h-screen bg-[#0a0a0a]">
      {showHeader && <Header />}
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/battle" element={<BattleArena />} />
        <Route path="/leaderboard" element={<Leaderboard />} />
        <Route path="/signin" element={<SignIn />} />
        <Route path="/statistics" element={<Statistics />} />
        <Route path="/about" element={<Landing />} />
      </Routes>
    </div>
  );
};

export default App;

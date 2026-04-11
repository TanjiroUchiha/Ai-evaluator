import React, { useState } from 'react';
import Card from './Card';
import ScoreBar from './ScoreBar';
import Button from './Button';
import MultiMetricScore from './MultiMetricScore';
import PromptIntelligence from './PromptIntelligence';
import PromptReplay from './PromptReplay';

const ResultPanel = ({ results, onRematch, promptA, promptB }) => {
  const [activeTab, setActiveTab] = useState('results');
  
  if (!results) return null;
  
  const { evaluationA, evaluationB } = results;
  
  // Mock multi-metric scores for demo
  const multiMetricA = {
    accuracy: 85,
    clarity: 78,
    efficiency: 92,
    adherence: 88,
    creativity: 75,
    robustness: 82
  };
  
  const multiMetricB = {
    accuracy: 79,
    clarity: 88,
    efficiency: 74,
    adherence: 85,
    creativity: 90,
    robustness: 76
  };
  
  // Mock prompt intelligence analysis
  const intelligenceA = {
    quality_score: 82,
    structure: {
      role: true,
      instruction: true,
      constraints: false
    },
    weaknesses: [
      'Missing specific constraints',
      'Could be more concise'
    ],
    optimizations: [
      'Add output format requirements',
      'Specify target audience'
    ]
  };
  
  const intelligenceB = {
    quality_score: 86,
    structure: {
      role: true,
      instruction: true,
      constraints: true
    },
    weaknesses: [
      'Slightly verbose opening'
    ],
    optimizations: [
      'Could add more context'
    ]
  };
  
  const handleVote = async (player) => {
    try {
      const response = await fetch('http://localhost:8000/api/vote', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          player: player,
          battle_id: results.battle_id || 'current_battle'
        })
      });
      
      if (response.ok) {
        alert(`Vote for Player ${player} submitted!`);
      }
    } catch (error) {
      console.error('Vote submission failed:', error);
    }
  };
  
  const calculateTotalScore = (scores) => {
    return Math.round((scores.accuracy + scores.clarity + scores.efficiency + scores.adherence + scores.creativity + scores.robustness) / 6);
  };
  
  const totalScoreA = calculateTotalScore(multiMetricA);
  const totalScoreB = calculateTotalScore(multiMetricB);
  const winner = totalScoreA > totalScoreB ? 'Player A' : totalScoreB > totalScoreA ? 'Player B' : 'Tie';
  
  const tabs = [
    { id: 'results', label: 'Results', icon: '🏆' },
    { id: 'metrics', label: 'Multi-Metric Analysis', icon: '📊' },
    { id: 'intelligence', label: 'Prompt Intelligence', icon: '🧠' },
    { id: 'replay', label: 'Prompt Replay', icon: '🔍' }
  ];
  
  return (
    <div className="space-y-6 fade-in pb-8">
      {/* Winner Banner */}
      <div className="text-center p-8 winner-banner">
        <h2 className="text-3xl font-extrabold text-white mb-2 text-center">
          {winner === 'Tie' ? "It's a Tie!" : `${winner} Wins`}
        </h2>
        <div className="text-[#b8bcc8] text-lg text-center">
          Multi-Metric AI Evaluation Complete
        </div>
        <div className="flex items-center justify-center gap-8 mt-4">
          <div className="text-center">
            <div className="text-[#667eea] text-sm">Player A</div>
            <div className="text-2xl font-bold text-white">{totalScoreA}</div>
          </div>
          <div className="text-[#b8bcc8] text-xl">VS</div>
          <div className="text-center">
            <div className="text-[#f093fb] text-sm">Player B</div>
            <div className="text-2xl font-bold text-white">{totalScoreB}</div>
          </div>
        </div>
      </div>
      
      {/* Tabs */}
      <div className="flex justify-center gap-2 flex-wrap">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`px-4 py-2 rounded-xl font-medium text-sm transition-all ${
              activeTab === tab.id 
                ? 'bg-[#667eea] text-white' 
                : 'bg-[#1a1a2e] text-[#b8bcc8] hover:bg-[#2d3561]'
            }`}
          >
            <span className="mr-2">{tab.icon}</span>
            {tab.label}
          </button>
        ))}
      </div>
      
      {/* Tab Content */}
      {activeTab === 'results' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <MultiMetricScore scores={multiMetricA} />
          <MultiMetricScore scores={multiMetricB} />
        </div>
      )}
      
      {activeTab === 'metrics' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <MultiMetricScore scores={multiMetricA} />
            <MultiMetricScore scores={multiMetricB} />
          </div>
          
          {/* Metric Comparison */}
          <Card className="glow">
            <h3 className="text-xl font-bold text-white mb-6 text-center">Head-to-Head Comparison</h3>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              {Object.keys(multiMetricA).map((metric) => {
                const scoreA = multiMetricA[metric];
                const scoreB = multiMetricB[metric];
                const winner = scoreA > scoreB ? 'A' : 'B';
                return (
                  <div key={metric} className="bg-[#1a1a2e] rounded-xl p-4 text-center">
                    <div className="text-[#b8bcc8] text-sm capitalize mb-2">{metric}</div>
                    <div className="flex items-center justify-center gap-3">
                      <span className={`font-bold ${winner === 'A' ? 'text-[#667eea]' : 'text-[#6c7293]'}`}>{scoreA}</span>
                      <span className="text-[#b8bcc8] text-xs">vs</span>
                      <span className={`font-bold ${winner === 'B' ? 'text-[#f093fb]' : 'text-[#6c7293]'}`}>{scoreB}</span>
                    </div>
                    <div className="mt-1 text-xs text-[#4facfe]">
                      Winner: Player {winner}
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>
        </div>
      )}
      
      {activeTab === 'intelligence' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <div className="text-center mb-4">
              <h3 className="text-lg font-bold text-[#667eea]">Player A Analysis</h3>
            </div>
            <PromptIntelligence analysis={intelligenceA} />
          </div>
          <div>
            <div className="text-center mb-4">
              <h3 className="text-lg font-bold text-[#f093fb]">Player B Analysis</h3>
            </div>
            <PromptIntelligence analysis={intelligenceB} />
          </div>
        </div>
      )}
      
      {activeTab === 'replay' && (
        <PromptReplay 
          playerA={{ prompt: promptA?.prompt || 'No prompt submitted' }}
          playerB={{ prompt: promptB?.prompt || 'No prompt submitted' }}
          analysisA={intelligenceA}
          analysisB={intelligenceB}
        />
      )}
      
      {/* Voting */}
      <div className="text-center pt-6">
        <Card className="inline-block glow">
          <div className="p-6">
            <h3 className="text-lg font-bold text-white mb-4 text-center">Audience Vote</h3>
            <p className="text-[#b8bcc8] text-sm mb-4">Vote for the better prompt regardless of AI scores</p>
            <div className="flex gap-4 justify-center">
              <Button onClick={() => handleVote('A')} size="small" className="hover-lift">
                Player A
              </Button>
              <Button onClick={() => handleVote('B')} size="small" className="hover-lift">
                Player B
              </Button>
            </div>
          </div>
        </Card>
      </div>
      
      {/* Rematch */}
      <div className="text-center">
        <Button onClick={onRematch} size="medium" className="hover-lift">
          New Battle
        </Button>
      </div>
    </div>
  );
};

export default ResultPanel;

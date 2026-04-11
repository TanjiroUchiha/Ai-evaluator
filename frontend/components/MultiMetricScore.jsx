import React from 'react';
import Card from './Card';

const MultiMetricScore = ({ scores }) => {
  if (!scores) return null;

  const metrics = [
    { key: 'accuracy', label: 'Accuracy', icon: '🎯', color: '#4facfe', desc: 'Correctness of output' },
    { key: 'clarity', label: 'Clarity', icon: '✨', color: '#f093fb', desc: 'How clear and understandable' },
    { key: 'efficiency', label: 'Token Efficiency', icon: '⚡', color: '#fa709a', desc: 'Conciseness vs verbosity' },
    { key: 'adherence', label: 'Instruction Adherence', icon: '📋', color: '#667eea', desc: 'Following requirements' },
    { key: 'creativity', label: 'Creativity', icon: '🎨', color: '#30cfd0', desc: 'Novel approaches used' },
    { key: 'robustness', label: 'Robustness', icon: '🛡️', color: '#764ba2', desc: 'Handling edge cases' }
  ];

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-[#4facfe]';
    if (score >= 60) return 'text-[#f093fb]';
    if (score >= 40) return 'text-[#fa709a]';
    return 'text-[#f5576c]';
  };

  const getScoreBg = (score) => {
    if (score >= 80) return 'bg-gradient-to-r from-[#4facfe] to-[#00f2fe]';
    if (score >= 60) return 'bg-gradient-to-r from-[#f093fb] to-[#f5576c]';
    if (score >= 40) return 'bg-gradient-to-r from-[#fa709a] to-[#fee140]';
    return 'bg-gradient-to-r from-[#667eea] to-[#764ba2]';
  };

  return (
    <Card className="glow">
      <h3 className="text-xl font-bold text-white mb-6 text-center">Multi-Metric AI Evaluation</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {metrics.map((metric) => {
          const score = scores[metric.key] || 0;
          return (
            <div key={metric.key} className="bg-[#1a1a2e] rounded-xl p-4">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <span className="text-xl">{metric.icon}</span>
                  <div>
                    <div className="text-white font-semibold text-sm">{metric.label}</div>
                    <div className="text-[#6c7293] text-xs">{metric.desc}</div>
                  </div>
                </div>
                <div className={`text-2xl font-extrabold ${getScoreColor(score)}`}>
                  {score}
                </div>
              </div>
              
              {/* Progress bar */}
              <div className="w-full bg-[#0f0f23] rounded-full h-2 overflow-hidden">
                <div 
                  className={`h-full ${getScoreBg(score)} transition-all duration-500`}
                  style={{ width: `${score}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {/* Overall Score */}
      <div className="mt-6 pt-6 border-t border-[#2d3561]">
        <div className="flex items-center justify-center gap-4">
          <span className="text-[#b8bcc8] text-sm uppercase tracking-wider">Composite Score</span>
          <span className="text-4xl font-extrabold text-gradient">
            {Math.round(Object.values(scores).reduce((a, b) => a + b, 0) / Object.keys(scores).length)}/100
          </span>
        </div>
      </div>
    </Card>
  );
};

export default MultiMetricScore;

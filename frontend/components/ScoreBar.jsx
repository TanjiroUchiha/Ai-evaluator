import React from 'react';

const ScoreBar = ({ 
  label, 
  score, 
  maxScore = 10, 
  color = 'green'
}) => {
  const getBarColor = (score, maxScore) => {
    const percentage = (score / maxScore) * 100;
    if (percentage >= 80) return 'bg-gradient-to-r from-[#4facfe] to-[#00f2fe]';
    if (percentage >= 60) return 'bg-gradient-to-r from-[#fa709a] to-[#fee140]';
    if (percentage >= 40) return 'bg-gradient-to-r from-[#f093fb] to-[#f5576c]';
    return 'bg-gradient-to-r from-[#667eea] to-[#764ba2]';
  };
  
  const percentage = (score / maxScore) * 100;
  
  return (
    <div className="space-y-2">
      <div className="flex justify-between items-center">
        <span className="text-xs text-[#b8bcc8] font-medium uppercase tracking-wide text-center">{label}</span>
        <span className="text-xs text-white font-semibold text-center">{score}/{maxScore}</span>
      </div>
      <div className="w-full bg-[#1a1a2e] rounded-full overflow-hidden">
        <div 
          className={`h-3 score-bar ${getBarColor(score, maxScore)}`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  );
};

export default ScoreBar;

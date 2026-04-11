import React from 'react';
import Card from './Card';

const PromptIntelligence = ({ analysis }) => {
  if (!analysis) return null;

  const { structure, weaknesses, optimizations, quality_score } = analysis;

  return (
    <div className="space-y-6">
      {/* Quality Score */}
      <div className="text-center">
        <div className="inline-flex items-center gap-4">
          <span className="text-[#b8bcc8] text-sm uppercase tracking-wider">Prompt Quality</span>
          <span className="text-4xl font-extrabold text-gradient">{quality_score}/100</span>
        </div>
      </div>

      {/* Structure Breakdown */}
      <Card className="glow">
        <h3 className="text-lg font-bold text-white mb-4 text-center">Prompt Structure Analysis</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="text-center p-4 bg-[#1a1a2e] rounded-xl">
            <div className="text-2xl mb-2">🎯</div>
            <div className="text-sm text-[#b8bcc8] mb-1">Role Definition</div>
            <div className={`text-sm font-semibold ${structure?.role ? 'text-[#4facfe]' : 'text-[#f5576c]'}`}>
              {structure?.role ? 'Present' : 'Missing'}
            </div>
          </div>
          <div className="text-center p-4 bg-[#1a1a2e] rounded-xl">
            <div className="text-2xl mb-2">📋</div>
            <div className="text-sm text-[#b8bcc8] mb-1">Clear Instructions</div>
            <div className={`text-sm font-semibold ${structure?.instruction ? 'text-[#4facfe]' : 'text-[#f5576c]'}`}>
              {structure?.instruction ? 'Present' : 'Missing'}
            </div>
          </div>
          <div className="text-center p-4 bg-[#1a1a2e] rounded-xl">
            <div className="text-2xl mb-2">⚙️</div>
            <div className="text-sm text-[#b8bcc8] mb-1">Constraints</div>
            <div className={`text-sm font-semibold ${structure?.constraints ? 'text-[#4facfe]' : 'text-[#f5576c]'}`}>
              {structure?.constraints ? 'Present' : 'Missing'}
            </div>
          </div>
        </div>
      </Card>

      {/* Weakness Detection */}
      {weaknesses && weaknesses.length > 0 && (
        <Card className="glow border-l-4 border-l-[#f5576c]">
          <h3 className="text-lg font-bold text-white mb-4 text-center">⚠️ Weaknesses Detected</h3>
          <ul className="space-y-2">
            {weaknesses.map((weakness, index) => (
              <li key={index} className="flex items-start gap-3 text-[#b8bcc8] text-sm">
                <span className="text-[#f5576c] mt-0.5">•</span>
                <span>{weakness}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {/* Optimization Suggestions */}
      {optimizations && optimizations.length > 0 && (
        <Card className="glow border-l-4 border-l-[#4facfe]">
          <h3 className="text-lg font-bold text-white mb-4 text-center">💡 Optimization Suggestions</h3>
          <ul className="space-y-2">
            {optimizations.map((opt, index) => (
              <li key={index} className="flex items-start gap-3 text-[#b8bcc8] text-sm">
                <span className="text-[#4facfe] mt-0.5">→</span>
                <span>{opt}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}
    </div>
  );
};

export default PromptIntelligence;

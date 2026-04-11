import React from 'react';
import Card from './Card';

const PromptReplay = ({ playerA, playerB, analysisA, analysisB }) => {
  if (!playerA || !playerB) return null;

  const differences = [
    {
      aspect: 'Prompt Length',
      a: playerA.prompt?.length || 0,
      b: playerB.prompt?.length || 0,
      winner: (playerA.prompt?.length || 0) < (playerB.prompt?.length || 0) ? 'A' : 'B',
      reason: 'Shorter prompts are often more efficient'
    },
    {
      aspect: 'Structure Score',
      a: analysisA?.quality_score || 0,
      b: analysisB?.quality_score || 0,
      winner: (analysisA?.quality_score || 0) > (analysisB?.quality_score || 0) ? 'A' : 'B',
      reason: 'Better structured prompts yield better results'
    }
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center">
        <h2 className="text-2xl font-bold text-white mb-2">Prompt Replay Analysis</h2>
        <p className="text-[#b8bcc8] text-sm">See why one prompt performed better than the other</p>
      </div>

      {/* Side by Side Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Player A */}
        <Card className="glow border-l-4 border-l-[#667eea]">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-bold text-white">Player A Prompt</h3>
            <span className="px-3 py-1 bg-[#667eea] text-white text-xs rounded-full">Score: {analysisA?.quality_score || '?'}</span>
          </div>
          <div className="bg-[#0f0f23] rounded-xl p-4 mb-4">
            <p className="text-[#b8bcc8] text-sm whitespace-pre-wrap">{playerA.prompt}</p>
          </div>
          {analysisA?.structure && (
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="text-[#6c7293]">Role Defined</span>
                <span className={analysisA.structure.role ? 'text-[#4facfe]' : 'text-[#f5576c]'}>
                  {analysisA.structure.role ? 'Yes' : 'No'}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-[#6c7293]">Clear Instructions</span>
                <span className={analysisA.structure.instruction ? 'text-[#4facfe]' : 'text-[#f5576c]'}>
                  {analysisA.structure.instruction ? 'Yes' : 'No'}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-[#6c7293]">Constraints Set</span>
                <span className={analysisA.structure.constraints ? 'text-[#4facfe]' : 'text-[#f5576c]'}>
                  {analysisA.structure.constraints ? 'Yes' : 'No'}
                </span>
              </div>
            </div>
          )}
        </Card>

        {/* Player B */}
        <Card className="glow border-l-4 border-l-[#f093fb]">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-bold text-white">Player B Prompt</h3>
            <span className="px-3 py-1 bg-[#f093fb] text-white text-xs rounded-full">Score: {analysisB?.quality_score || '?'}</span>
          </div>
          <div className="bg-[#0f0f23] rounded-xl p-4 mb-4">
            <p className="text-[#b8bcc8] text-sm whitespace-pre-wrap">{playerB.prompt}</p>
          </div>
          {analysisB?.structure && (
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs">
                <span className="text-[#6c7293]">Role Defined</span>
                <span className={analysisB.structure.role ? 'text-[#4facfe]' : 'text-[#f5576c]'}>
                  {analysisB.structure.role ? 'Yes' : 'No'}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-[#6c7293]">Clear Instructions</span>
                <span className={analysisB.structure.instruction ? 'text-[#4facfe]' : 'text-[#f5576c]'}>
                  {analysisB.structure.instruction ? 'Yes' : 'No'}
                </span>
              </div>
              <div className="flex items-center justify-between text-xs">
                <span className="text-[#6c7293]">Constraints Set</span>
                <span className={analysisB.structure.constraints ? 'text-[#4facfe]' : 'text-[#f5576c]'}>
                  {analysisB.structure.constraints ? 'Yes' : 'No'}
                </span>
              </div>
            </div>
          )}
        </Card>
      </div>

      {/* Key Differences */}
      <Card className="glow">
        <h3 className="text-lg font-bold text-white mb-4 text-center">🔍 Key Differences</h3>
        <div className="space-y-3">
          {differences.map((diff, index) => (
            <div key={index} className="bg-[#1a1a2e] rounded-xl p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-white font-semibold">{diff.aspect}</span>
                <span className={`text-sm ${diff.winner === 'A' ? 'text-[#667eea]' : 'text-[#f093fb]'}`}>
                  Winner: Player {diff.winner}
                </span>
              </div>
              <div className="flex items-center gap-4 text-sm mb-2">
                <span className="text-[#667eea]">A: {diff.a}</span>
                <span className="text-[#b8bcc8]">vs</span>
                <span className="text-[#f093fb]">B: {diff.b}</span>
              </div>
              <p className="text-[#6c7293] text-xs">{diff.reason}</p>
            </div>
          ))}
        </div>
      </Card>

      {/* Learning Takeaways */}
      <Card className="glow border-l-4 border-l-[#4facfe]">
        <h3 className="text-lg font-bold text-white mb-4 text-center">📚 Learning Takeaways</h3>
        <ul className="space-y-2 text-sm text-[#b8bcc8]">
          <li className="flex items-start gap-2">
            <span className="text-[#4facfe]">→</span>
            <span>Well-structured prompts with clear roles perform better</span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-[#4facfe]">→</span>
            <span>Specific constraints help AI stay focused on the task</span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-[#4facfe]">→</span>
            <span>Concise prompts often outperform verbose ones</span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-[#4facfe]">→</span>
            <span>Clear instructions beat ambiguous requirements</span>
          </li>
        </ul>
      </Card>
    </div>
  );
};

export default PromptReplay;

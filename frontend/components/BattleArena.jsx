import React, { useState, useEffect } from 'react';
import Card from './Card';
import PromptBox from './PromptBox';
import Timer from './Timer';
import ResultPanel from './ResultPanel';
import Loader from './Loader';
import Button from './Button';
import ChallengeTypes from './ChallengeTypes';
import { getChallenge, evaluateSubmission, getChallenges, analyzeReplay, castVote, saveBattleResult, createLiveBattle, joinLiveBattle, getBattleStatus, getLiveLeaderboard, generateQuestion } from '../services/api';

const BattleArena = () => {
  const [problem, setProblem] = useState(null);
  const [promptA, setPromptA] = useState('');
  const [promptB, setPromptB] = useState('');
  const [submittedA, setSubmittedA] = useState(false);
  const [submittedB, setSubmittedB] = useState(false);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [battleStarted, setBattleStarted] = useState(false);
  const [timeUp, setTimeUp] = useState(false);
  const [challengeType, setChallengeType] = useState(null);
  const [showChallengeSelect, setShowChallengeSelect] = useState(true);
  const [replayAnalysis, setReplayAnalysis] = useState(null);
  const [showReplay, setShowReplay] = useState(false);
  const [audienceVotes, setAudienceVotes] = useState({ A: 0, B: 0 });
  const [battleId, setBattleId] = useState(null);
  
  // Live battle state
  const [liveBattleId, setLiveBattleId] = useState(null);
  const [isLiveBattle, setIsLiveBattle] = useState(false);
  const [showBattleRoom, setShowBattleRoom] = useState(false);
  const [liveLeaderboard, setLiveLeaderboard] = useState(null);
  const [userId] = useState(`user_${Date.now()}`);
  
  useEffect(() => {
    loadProblem();
  }, []);
  
  const loadProblem = async (type = 'algorithm') => {
    console.log('Loading problem for type:', type);
    try {
      setLoading(true);
      console.log('Step 1: Setting loading to true');
      
      // Instant challenge selection - no loading delay
      setShowChallengeSelect(false);
      
      // Try AI-generated question first
      try {
        console.log('🤖 Attempting to generate question with AI...');
        const aiQuestion = await generateQuestion('medium', type);
        if (aiQuestion) {
          const problem = {
            title: aiQuestion.title || 'AI-Generated Challenge',
            description: aiQuestion.description,
            difficulty: aiQuestion.difficulty || 'Medium',
            category: aiQuestion.category || type
          };
          setProblem(problem);
          setChallengeType(type);
          console.log('✅ Loaded AI-generated question:', problem);
          setLoading(false);
          return;
        }
      } catch (aiError) {
        console.log('AI generation failed, using backend challenges:', aiError);
      }
      
      // Fallback to backend challenges
      try {
        const response = await getChallenge(type);
        setProblem(response.challenge);
        console.log('Loaded challenge from backend:', response.challenge);
      } catch (backendError) {
        console.log('Backend challenge fetch failed, using fallback:', backendError);
        // Fallback to hardcoded challenges
        const challengeData = {
          debug: {
            title: "Debug the Sort Function",
            description: "This function should sort an array but returns undefined. Write a prompt to debug and fix: def sort_arr(arr): return arr.sort()"
          },
          optimize: {
            title: "Optimize SQL Query",
            description: "Write a prompt to optimize this query taking 5s on 1M rows: SELECT * FROM users WHERE email LIKE '%@gmail.com%'"
          },
          legal: {
            title: "Legal Contract Summary",
            description: "Write a prompt to summarize this contract, highlighting liability clauses and termination conditions in 3 bullet points."
          },
          marketing: {
            title: "Product Description",
            description: "Write a prompt to create compelling product copy for $500 noise-cancelling headphones that emphasizes value proposition."
          },
          security: {
            title: "Security Vulnerability Audit",
            description: "Write a prompt to identify 3 security vulnerabilities in: app.post('/login', (req, res) => { User.findOne({password: req.body.password}) })"
          },
          algorithm: {
            title: "Algorithm Design Challenge",
            description: "Write a prompt to design an efficient algorithm finding duplicate files across 10TB distributed storage."
          }
        };
        
        setProblem(challengeData[type] || challengeData.algorithm);
        setChallengeType(type);
      }
    } catch (error) {
      console.error('Failed to load problem:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const handleSubmitA = (prompt) => {
    console.log('BattleArena: Player A submitted:', prompt);
    setPromptA(prompt);
    setSubmittedA(true);
  };
  
  const handleSubmitB = (prompt) => {
    console.log('BattleArena: Player B submitted:', prompt);
    setPromptB(prompt);
    setSubmittedB(true);
  };
  
  useEffect(() => {
    if (submittedA || submittedB) {
      setBattleStarted(true);
    }
    
    if (submittedA && submittedB && !loading && !results) {
      console.log('Both submitted, calling submitPrompts');
      submitPrompts();
    }
  }, [submittedA, submittedB]);
  
  const submitPrompts = async () => {
    setLoading(true);
    console.log('🚀 submitPrompts called');
    console.log('📤 Prompt A:', promptA);
    console.log('📤 Prompt B:', promptB);
    console.log('📋 Problem:', problem);
    
    try {
      console.log('Submitting prompts for evaluation...');
      
      // Try API first, fallback to mock if it fails
      let resultA, resultB;
      
      try {
        console.log('📡 Calling evaluateSubmission for Player A...');
        resultA = await evaluateSubmission({
          prompt: promptA,
          code: "def bubble_sort(arr): return sorted(arr)",
          question: problem.description,
          test_cases: [{"input": "bubble_sort([5, 2, 8, 1, 9])", "expected": [1, 2, 5, 8, 9]}]
        });
        console.log('✅ Player A result:', resultA);
      } catch (errA) {
        console.error('❌ Player A API error:', errA);
        throw new Error('Player A evaluation failed: ' + errA.message);
      }
      
      try {
        console.log('📡 Calling evaluateSubmission for Player B...');
        resultB = await evaluateSubmission({
          prompt: promptB,
          code: "def bubble_sort(arr): return sorted(arr)",
          question: problem.description,
          test_cases: [{"input": "bubble_sort([5, 2, 8, 1, 9])", "expected": [1, 2, 5, 8, 9]}]
        });
        console.log('✅ Player B result:', resultB);
      } catch (errB) {
        console.error('❌ Player B API error:', errB);
        throw new Error('Player B evaluation failed: ' + errB.message);
      }
      
      console.log('Real results from API:', resultA, resultB);
      
      const winner = resultA.scoring?.composite_score > resultB.scoring?.composite_score ? 'A' : 'B';
      setResults({
        winner: winner,
        scoreA: resultA.scoring?.composite_score || 0,
        scoreB: resultB.scoring?.composite_score || 0,
        evaluationA: resultA,
        evaluationB: resultB
      });

      // Generate battle ID and save result
      const currentBattleId = `battle_${Date.now()}`;
      setBattleId(currentBattleId);
      
      try {
        await saveBattleResult({
          battle_id: currentBattleId,
          promptA: promptA,
          promptB: promptB,
          scoreA: resultA.scoring?.composite_score || 0,
          scoreB: resultB.scoring?.composite_score || 0,
          winner: winner
        });
        console.log('Battle result saved:', currentBattleId);
      } catch (saveError) {
        console.error('Failed to save battle result:', saveError);
      }

      // Analyze prompt replay
      try {
        console.log('Analyzing prompt replay...');
        const replayData = await analyzeReplay(promptA, promptB);
        setReplayAnalysis(replayData);
        console.log('Replay analysis:', replayData);
      } catch (replayError) {
        console.error('Failed to analyze replay:', replayError);
      }
    } catch (error) {
      console.error('Failed to submit prompts:', error);
      alert('Error: ' + error.message + '\n\nCheck browser console (F12) for details.');
    } finally {
      setLoading(false);
    }
  };
  
  const handleTimeUp = () => {
    setTimeUp(true);
    if (!submittedA) {
      setPromptA('Time up - no prompt submitted');
      setSubmittedA(true);
    }
    if (!submittedB) {
      setPromptB('Time up - no prompt submitted');
      setSubmittedB(true);
    }
    // Check if both players have submitted prompts
    if (submittedA && submittedB) {
      console.log('Both players submitted - battle evaluation starting');
    }
  };
  
  const handleRematch = () => {
    setProblem(null);
    setPromptA('');
    setPromptB('');
    setSubmittedA(false);
    setSubmittedB(false);
    setLoading(false);
    setResults(null);
    setBattleStarted(false);
    setTimeUp(false);
    setShowChallengeSelect(true);
    setChallengeType(null);
    setReplayAnalysis(null);
    setShowReplay(false);
    setAudienceVotes({ A: 0, B: 0 });
    setBattleId(null);
    setLiveBattleId(null);
    setIsLiveBattle(false);
    setShowBattleRoom(false);
    setLiveLeaderboard(null);
  };

  const handleVote = async (player) => {
    if (!battleId) return;
    
    try {
      const voteResult = await castVote(battleId, player, `user_${Date.now()}`);
      setAudienceVotes(voteResult.votes);
      console.log('Vote cast successfully:', voteResult);
    } catch (error) {
      console.error('Vote failed:', error);
    }
  };

  const toggleReplay = () => {
    setShowReplay(!showReplay);
  };

  const handleCreateLiveBattle = async () => {
    if (!problem) return;
    
    try {
      setLoading(true);
      const battleData = await createLiveBattle('pvp', userId, problem.description, {
        time_limit: 300,
        voting_time_limit: 60
      });
      setLiveBattleId(battleData.battle_id);
      setIsLiveBattle(true);
      setShowBattleRoom(true);
      console.log('Live battle created:', battleData);
    } catch (error) {
      console.error('Failed to create live battle:', error);
      alert('Failed to create live battle');
    } finally {
      setLoading(false);
    }
  };

  const handleJoinLiveBattle = async (battleIdToJoin) => {
    try {
      setLoading(true);
      await joinLiveBattle(battleIdToJoin, userId, `Player_${userId.slice(-4)}`, false);
      setLiveBattleId(battleIdToJoin);
      setIsLiveBattle(true);
      setShowBattleRoom(true);
      console.log('Joined live battle:', battleIdToJoin);
    } catch (error) {
      console.error('Failed to join live battle:', error);
      alert('Failed to join live battle');
    } finally {
      setLoading(false);
    }
  };

  const handleRefreshLeaderboard = async () => {
    try {
      const leaderboard = await getLiveLeaderboard();
      setLiveLeaderboard(leaderboard);
    } catch (error) {
      console.error('Failed to fetch leaderboard:', error);
    }
  };

  useEffect(() => {
    if (isLiveBattle) {
      const interval = setInterval(handleRefreshLeaderboard, 5000);
      handleRefreshLeaderboard();
      return () => clearInterval(interval);
    }
  }, [isLiveBattle]);
  
  if (!problem) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#0f0f23]">
        <Loader size="large" text="Loading battle arena..." />
      </div>
    );
  }
  
  const getChallengeColor = (type) => {
    const colors = {
      debug: 'from-[#f5576c] to-[#fa709a]',
      optimize: 'from-[#4facfe] to-[#00f2fe]',
      legal: 'from-[#667eea] to-[#764ba2]',
      marketing: 'from-[#f093fb] to-[#f5576c]',
      security: 'from-[#30cfd0] to-[#330867]',
      algorithm: 'from-[#fa709a] to-[#fee140]'
    };
    return colors[type] || 'from-[#667eea] to-[#764ba2]';
  };

  const getChallengeLabel = (type) => {
    const labels = {
      debug: 'Technical',
      optimize: 'Database',
      legal: 'Legal & Compliance',
      marketing: 'Marketing',
      security: 'Security',
      algorithm: 'Algorithm'
    };
    return labels[type] || 'Challenge';
  };

  return (
    <div className="min-h-screen flex flex-col bg-[#0a0a0a]">
      {/* Battle Header */}
      <header className="bg-[#0f1419] border border-[#1e293b] rounded-2xl mx-6 mt-6 mb-6 p-6">
        <div className="flex items-center justify-between">
          {/* PA Logo */}
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-[#667eea] to-[#764ba2] rounded-xl flex items-center justify-center">
              <span className="text-white font-bold">PA</span>
            </div>
            <span className="text-white font-bold text-xl">PromptArena</span>
          </div>

          {/* Player VS */}
          <div className="flex items-center gap-6">
            <span className="text-[#94a3b8]">Player A</span>
            <span className="text-[#667eea] font-bold text-2xl">VS</span>
            <span className="text-[#94a3b8]">Player B</span>
          </div>

          {/* Battle Controls */}
          <div className="flex items-center gap-4">
            <button
              onClick={handleCreateLiveBattle}
              disabled={!problem || loading}
              className="bg-gradient-to-r from-[#667eea] to-[#764ba2] hover:from-[#764ba2] hover:to-[#667eea] text-white font-bold py-2 px-4 rounded-xl transition-all disabled:opacity-50"
            >
              Create Live Battle
            </button>
            
            <button
              onClick={handleRefreshLeaderboard}
              className="bg-[#1e293b] hover:bg-[#334155] text-white font-bold py-2 px-4 rounded-xl transition-all"
            >
              Refresh Leaderboard
            </button>

            {/* Timer */}
            <div className="bg-[#0f1419] border border-[#334155] rounded-2xl px-8 py-4">
              <Timer
                initialTime={60}
                onTimeUp={handleTimeUp}
                isActive={battleStarted && !loading && !results}
              />
            </div>
          </div>
        </div>

        {/* Live Leaderboard */}
        {liveLeaderboard && (
          <div className="mt-4 bg-[#1e293b] rounded-xl p-4">
            <h4 className="text-white font-bold mb-2">Live Leaderboard</h4>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <h5 className="text-[#94a3b8] text-sm mb-1">Top Audience</h5>
                {liveLeaderboard.top_audience?.slice(0, 3).map((user, idx) => (
                  <div key={idx} className="text-white text-sm">{user.username}: {user.reputation}</div>
                ))}
              </div>
              <div>
                <h5 className="text-[#94a3b8] text-sm mb-1">Top Participants</h5>
                {liveLeaderboard.top_participants?.slice(0, 3).map((user, idx) => (
                  <div key={idx} className="text-white text-sm">{user.username}: {user.score}</div>
                ))}
              </div>
            </div>
          </div>
        )}
      </header>
      
      {/* Main Content */}
      <div className="flex-1 px-6 pb-8">
        {showChallengeSelect ? (
          <div className="h-full">
            <ChallengeTypes 
              selectedType={challengeType} 
              onSelectType={(type) => loadProblem(type)} 
            />
          </div>
        ) : loading ? (
          <div className="h-full flex items-center justify-center">
            <Loader size="large" text="AI is analyzing prompts with multi-metric evaluation..." />
          </div>
        ) : results ? (
          <div className="h-full overflow-y-auto">
            <ResultPanel 
              results={results} 
              onRematch={handleRematch} 
              promptA={{ prompt: promptA }}
              promptB={{ prompt: promptB }}
            />
            
            {/* Audience Voting Section */}
            <div className="mt-6 bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
              <h3 className="text-white font-bold text-xl mb-4">Audience Voting</h3>
              <div className="flex gap-4">
                <button
                  onClick={() => handleVote('A')}
                  className="flex-1 bg-gradient-to-r from-[#3b82f6] to-[#2563eb] hover:from-[#2563eb] hover:to-[#1d4ed8] text-white font-bold py-4 px-6 rounded-xl transition-all"
                >
                  Vote for Player A ({audienceVotes.A} votes)
                </button>
                <button
                  onClick={() => handleVote('B')}
                  className="flex-1 bg-gradient-to-r from-[#ef4444] to-[#dc2626] hover:from-[#dc2626] hover:to-[#b91c1c] text-white font-bold py-4 px-6 rounded-xl transition-all"
                >
                  Vote for Player B ({audienceVotes.B} votes)
                </button>
              </div>
            </div>

            {/* Prompt Replay Section */}
            <div className="mt-6 bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-white font-bold text-xl">Prompt Replay Analysis</h3>
                <button
                  onClick={toggleReplay}
                  className="bg-[#667eea] hover:bg-[#764ba2] text-white font-bold py-2 px-4 rounded-lg transition-all"
                >
                  {showReplay ? 'Hide Analysis' : 'Show Analysis'}
                </button>
              </div>
              
              {showReplay && replayAnalysis && (
                <div className="space-y-4">
                  <div className="bg-[#1e293b] rounded-xl p-4">
                    <h4 className="text-[#94a3b8] font-semibold mb-2">Similarity Score</h4>
                    <p className="text-white text-2xl font-bold">{replayAnalysis.similarity_score || 0}%</p>
                  </div>
                  
                  <div className="bg-[#1e293b] rounded-xl p-4">
                    <h4 className="text-[#94a3b8] font-semibold mb-2">Key Differences</h4>
                    {replayAnalysis.differences && replayAnalysis.differences.length > 0 ? (
                      <ul className="space-y-2">
                        {replayAnalysis.differences.slice(0, 5).map((diff, idx) => (
                          <li key={idx} className="text-white flex items-start gap-2">
                            <span className={`inline-block w-2 h-2 rounded-full mt-2 ${
                              diff.impact === 'high' ? 'bg-red-500' : 
                              diff.impact === 'medium' ? 'bg-yellow-500' : 'bg-green-500'
                            }`}></span>
                            <span>{diff.content || 'Difference'}</span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-[#94a3b8]">No significant differences found</p>
                    )}
                  </div>

                  {replayAnalysis.insights && replayAnalysis.insights.length > 0 && (
                    <div className="bg-[#1e293b] rounded-xl p-4">
                      <h4 className="text-[#94a3b8] font-semibold mb-2">Insights</h4>
                      <ul className="space-y-2">
                        {replayAnalysis.insights.map((insight, idx) => (
                          <li key={idx} className="text-[#94a3b8]">• {insight}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
              
              {showReplay && !replayAnalysis && (
                <p className="text-[#94a3b8]">No replay analysis available</p>
              )}
            </div>
          </div>
        ) : (
          <div className="h-full grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Player A */}
            <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-1 h-8 bg-[#3b82f6] rounded-full"></div>
                <h2 className="text-white font-bold text-xl">Player A</h2>
              </div>
              <PromptBox
                player="Player A"
                onSubmit={handleSubmitA}
                disabled={submittedA || timeUp}
                value={promptA}
                compact
              />
            </div>
            
            {/* Challenge */}
            <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-1 h-8 bg-[#f59e0b] rounded-full"></div>
                <h2 className="text-white font-bold text-xl">Challenge</h2>
              </div>
              
              <div className="bg-[#1a1f2e] rounded-xl p-6 border border-[#2d3748]">
                {/* Tags */}
                <div className="flex gap-2 mb-4">
                  <span className={`px-3 py-1 bg-gradient-to-r ${getChallengeColor(challengeType)} text-white text-xs rounded-full`}>
                    {getChallengeLabel(challengeType)}
                  </span>
                  <span className="px-3 py-1 bg-[#dc2626] text-white text-xs rounded-full">
                    Expert
                  </span>
                </div>
                
                {/* Title */}
                <h3 className="text-[#fbbf24] font-bold text-lg mb-3">{problem.title}</h3>
                
                {/* Description */}
                <p className="text-[#94a3b8] text-sm mb-4">{problem.description}</p>
                
                {/* Code/Content Section */}
                <div className="mt-4">
                  <p className="text-[#64748b] text-xs mb-2">Code/Content to Work With:</p>
                  <div className="bg-[#0a0a0a] rounded-lg p-4 font-mono text-xs text-[#64748b] border border-[#1e293b]">
                    <p>PRIVACY_POLICY</p>
                    <p>We collect user data to improve</p>
                    <p>our services.</p>
                    <p>Data is stored securely.</p>
                    <p>Users can request data deletion.</p>
                    <p>We may share data with partners.</p>
                  </div>
                </div>
              </div>
              
              {timeUp && (
                <div className="mt-4 p-3 bg-red-500/20 border border-red-500 rounded-xl text-red-400 text-sm text-center">
                  Time's up!
                </div>
              )}
            </div>
            
            {/* Player B */}
            <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6">
              <div className="flex items-center gap-3 mb-6">
                <div className="w-1 h-8 bg-[#a855f7] rounded-full"></div>
                <h2 className="text-white font-bold text-xl">Player B</h2>
              </div>
              <PromptBox
                player="Player B"
                onSubmit={handleSubmitB}
                disabled={submittedB || timeUp}
                value={promptB}
                compact
              />
            </div>
          </div>
        )}
        
        {/* Status */}
        {battleStarted && !loading && !results && (
          <div className="mt-6 text-center">
            <div className="inline-flex items-center gap-2 px-6 py-3 bg-[#1a1f2e] border border-[#2d3748] rounded-full">
              <div className="w-2 h-2 bg-[#3b82f6] rounded-full animate-pulse"></div>
              <span className="text-[#94a3b8] text-sm">
                {submittedA && submittedB ? 'AI Analyzing with Multi-Metric Scoring...' : 
                 submittedA ? 'Waiting for Player B...' : 
                 submittedB ? 'Waiting for Player A...' : 
                 'Battle in progress...'}
              </span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default BattleArena;

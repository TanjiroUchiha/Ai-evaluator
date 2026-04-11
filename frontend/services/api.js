import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8002/api';

console.log('🔧 API Service initializing with baseURL:', API_BASE_URL);

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 second timeout
});

// Add request interceptor for debugging
api.interceptors.request.use(
  (config) => {
    console.log('📤 API Request:', config.method.toUpperCase(), config.url, config.data);
    return config;
  },
  (error) => {
    console.error('❌ API Request Error:', error);
    return Promise.reject(error);
  }
);

// Add response interceptor for debugging
api.interceptors.response.use(
  (response) => {
    console.log('📥 API Response:', response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error('❌ API Response Error:', error.message);
    if (error.response) {
      console.error('   Status:', error.response.status);
      console.error('   Data:', error.response.data);
    } else if (error.request) {
      console.error('   No response received - backend might be down');
      console.error('   Request:', error.request);
    }
    return Promise.reject(error);
  }
);

// User Management
export const registerUser = async (username, email) => {
  const response = await api.post('/users/register', null, {
    params: { username, email }
  });
  return response.data;
};

export const getUser = async (userId) => {
  const response = await api.get(`/users/${userId}`);
  return response.data;
};

export const updateUser = async (userId, updateData) => {
  const response = await api.put(`/users/${userId}`, updateData);
  return response.data;
};

export const getUserStats = async (userId) => {
  const response = await api.get(`/users/${userId}/stats`);
  return response.data;
};

// Battle Management
export const createBattle = async (battleType, creatorId, question, config) => {
  const response = await api.post('/battles', null, {
    params: { battle_type: battleType, creator_id: creatorId, question },
    data: config
  });
  return response.data;
};

export const getBattle = async (battleId) => {
  const response = await api.get(`/battles/${battleId}`);
  return response.data;
};

export const getActiveBattles = async () => {
  const response = await api.get('/battles/active');
  return response.data;
};

export const joinBattle = async (battleId, userId, username, isAudience = false) => {
  const response = await api.put(`/battles/${battleId}/join`, null, {
    params: { user_id: userId, username, is_audience: isAudience }
  });
  return response.data;
};

// Challenge Management
export const getAllChallenges = async () => {
  const response = await api.get('/challenges');
  return response.data;
};

export const getChallenge = async (challengeId) => {
  const response = await api.get(`/challenges/${challengeId}`);
  return response.data;
};

export const getChallengesByType = async (challengeType, difficulty) => {
  const response = await api.get(`/challenges/type/${challengeType}`, {
    params: { difficulty }
  });
  return response.data;
};

// Tutorial Management
export const getAllTutorials = async () => {
  const response = await api.get('/tutorials');
  return response.data;
};

export const getTutorial = async (tutorialId) => {
  const response = await api.get(`/tutorials/${tutorialId}`);
  return response.data;
};

export const getTutorialsByPath = async (learningPath) => {
  const response = await api.get(`/tutorials/path/${learningPath}`);
  return response.data;
};

// Achievement Management
export const getAllAchievements = async () => {
  const response = await api.get('/achievements');
  return response.data;
};

export const getAchievement = async (achievementId) => {
  const response = await api.get(`/achievements/${achievementId}`);
  return response.data;
};

// Leaderboard
export const getLeaderboard = async (limit = 50) => {
  const response = await api.get('/leaderboard', {
    params: { limit }
  });
  return response.data;
};

export const getUserRank = async (userId) => {
  const response = await api.get(`/leaderboard/rank/${userId}`);
  return response.data;
};

// Submission Evaluation
export const evaluateSubmission = async (submissionData) => {
  console.log('🚀 Frontend: Sending evaluation request:', submissionData);
  try {
    const response = await api.post('/evaluate', submissionData);
    console.log('✅ Frontend: Got response:', response.data);
    console.log('📊 Source:', response.data?.ai_evaluation?.evaluation_source || 'unknown');
    return response.data;
  } catch (error) {
    console.error('❌ Frontend: API Error:', error.message);
    throw error;
  }
};

export const createSubmission = async (submissionData, userId) => {
  const response = await api.post('/submissions', submissionData, {
    params: { user_id: userId }
  });
  return response.data;
};

// System Statistics
export const getHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

export const getSystemStats = async () => {
  console.log('Getting system stats...');
  try {
    const response = await api.get('/stats');
    console.log('System stats:', response.data);
    return response.data;
  } catch (error) {
    console.error('Failed to get system stats:', error);
    return {
      total_battles: 0,
      total_users: 0,
      avg_score: 0,
      top_score: 0
    };
  }
};

// Prompt Replay System
export const analyzeReplay = async (prompt1, prompt2) => {
  console.log('🔄 Analyzing prompt replay:', prompt1, prompt2);
  try {
    const response = await api.post('/replay', { prompt1, prompt2 });
    console.log('✅ Replay analysis:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Replay analysis error:', error);
    throw error;
  }
};

// Audience Voting
export const castVote = async (battleId, player, voterId = 'anonymous') => {
  console.log('🗳️ Casting vote:', { battleId, player, voterId });
  try {
    const response = await api.post('/vote', { battle_id: battleId, player, voter_id: voterId });
    console.log('✅ Vote cast:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Vote error:', error);
    throw error;
  }
};

export const getVotes = async (battleId) => {
  console.log('📊 Getting votes for battle:', battleId);
  try {
    const response = await api.get(`/votes/${battleId}`);
    console.log('✅ Votes:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Get votes error:', error);
    throw error;
  }
};

// Battle Results
export const saveBattleResult = async (battleData) => {
  console.log('💾 Saving battle result:', battleData);
  try {
    const response = await api.post('/battle/result', battleData);
    console.log('✅ Battle saved:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Save battle error:', error);
    throw error;
  }
};

// Challenges
export const getChallenges = async () => {
  console.log('📋 Fetching challenges...');
  try {
    const response = await api.get('/challenges');
    console.log('✅ Challenges:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Get challenges error:', error);
    throw error;
  }
};

// Live Battle System
export const createLiveBattle = async (battleType, creatorId, question, config = {}) => {
  console.log('🎮 Creating live battle:', { battleType, creatorId, question });
  try {
    const response = await api.post('/battle/create', {
      battle_type: battleType,
      creator_id: creatorId,
      question,
      config
    });
    console.log('✅ Battle created:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Create battle error:', error);
    throw error;
  }
};

export const joinLiveBattle = async (battleId, userId, username, isAudience = false) => {
  console.log('🎮 Joining live battle:', { battleId, userId, username, isAudience });
  try {
    const response = await api.post(`/battle/${battleId}/join`, {
      user_id: userId,
      username,
      is_audience: isAudience
    });
    console.log('✅ Joined live battle:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Join live battle error:', error);
    throw error;
  }
};

export const getBattleStatus = async (battleId) => {
  console.log('🎮 Getting battle status:', battleId);
  try {
    const response = await api.get(`/battle/${battleId}/status`);
    console.log('✅ Battle status:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Get battle status error:', error);
    throw error;
  }
};

export const submitLivePrompt = async (battleId, userId, prompt) => {
  console.log('🎮 Submitting live prompt:', { battleId, userId });
  try {
    const response = await api.post(`/battle/${battleId}/submit`, {
      user_id: userId,
      prompt
    });
    console.log('✅ Prompt submitted:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Submit prompt error:', error);
    throw error;
  }
};

export const getLiveLeaderboard = async () => {
  console.log('🏆 Getting live leaderboard...');
  try {
    const response = await api.get('/battle/leaderboard');
    console.log('✅ Leaderboard:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Get leaderboard error:', error);
    throw error;
  }
};

export const generateQuestion = async (difficulty = 'medium', category = 'general') => {
  console.log('🤖 Generating question with AI...');
  try {
    const response = await api.post('/generate-question', { difficulty, category });
    console.log('✅ AI-generated question:', response.data);
    return response.data;
  } catch (error) {
    console.error('❌ Generate question error:', error);
    return null;
  }
};

export default api;

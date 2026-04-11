import React, { useState, useEffect } from 'react';
import { generateQuestion } from '../services/api';

const ChallengeTypes = ({ selectedType, onSelectType }) => {
  const [challengeTypes, setChallengeTypes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAIChallenges();
  }, []);

  const loadAIChallenges = async () => {
    try {
      setLoading(true);
      const categories = [
        { id: 'debug', category: 'TECHNICAL CHALLENGE', color: '#3b82f6' },
        { id: 'legal', category: 'LEGAL & COMPLIANCE', color: '#f59e0b' },
        { id: 'marketing', category: 'BUSINESS & MARKETING', color: '#f59e0b' },
        { id: 'optimize', category: 'DATA & ANALYTICS', color: '#10b981' },
        { id: 'algorithm', category: 'MODERN DEVELOPMENT', color: '#8b5cf6' },
        { id: 'security', category: 'PRIVACY & SECURITY', color: '#f43f5e' }
      ];

      const aiChallenges = await Promise.all(
        categories.map(async (cat) => {
          const aiChallenge = await generateQuestion('medium', cat.id);
          if (aiChallenge) {
            return {
              id: cat.id,
              category: cat.category,
              title: aiChallenge.title || `${cat.category.split(' ')[0]} Challenge`,
              description: aiChallenge.description || `AI-generated challenge for ${cat.category.toLowerCase()}`,
              features: generateFeatures(cat.id),
              color: cat.color
            };
          }
          return null;
        })
      );

      const validChallenges = aiChallenges.filter(Boolean);
      setChallengeTypes(validChallenges);
    } catch (error) {
      console.error('Failed to load AI challenges:', error);
      // Fallback to basic challenges
      setChallengeTypes(categories.map(cat => ({
        id: cat.id,
        category: cat.category,
        title: `${cat.category.split(' ')[0]} Challenge`,
        description: `AI-powered challenge for ${cat.category.toLowerCase()}`,
        features: generateFeatures(cat.id),
        color: cat.color
      })));
    } finally {
      setLoading(false);
    }
  };

  const generateFeatures = (type) => {
    const featureMap = {
      debug: ['Code analysis and debugging', 'Performance optimization', 'Edge case identification'],
      legal: ['Legal document analysis', 'Plain language summaries', 'Compliance checking'],
      marketing: ['B2B email generation', 'Technical content creation', 'ROI-focused messaging'],
      optimize: ['Query performance analysis', 'Index optimization', 'Database tuning'],
      algorithm: ['Code modernization', 'Pattern refactoring', 'Best practices implementation'],
      security: ['GDPR compliance checking', 'Privacy gap analysis', 'Risk assessment']
    };
    return featureMap[type] || ['AI-powered analysis', 'Automated evaluation', 'Smart suggestions'];
  };

  return (
    <div className="h-full overflow-y-auto py-8">
      <div className="max-w-7xl mx-auto px-6">
        {/* Header */}
        <div className="text-center mb-10">
          <h1 className="text-4xl font-bold text-white mb-3">Choose Your Challenge</h1>
          <p className="text-[#64748b] text-lg">Select a real-world scenario to test your prompt engineering skills</p>
        </div>

        {/* Challenge Grid */}
        {loading ? (
          <div className="flex items-center justify-center py-20">
            <div className="text-white text-lg">AI is generating challenges...</div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {challengeTypes.map((type) => (
              <div 
                key={type.id}
                className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6 hover:border-[#334155] transition-all cursor-pointer group"
                onClick={() => onSelectType(type.id)}
              >
                {/* Category */}
                <div className="text-[#64748b] text-xs font-medium tracking-wider uppercase mb-3">
                  {type.category}
                </div>

                {/* Title */}
                <h3 className="text-white font-bold text-xl mb-3 group-hover:text-[#3b82f6] transition-colors">
                  {type.title}
                </h3>

                {/* Description */}
                <p className="text-[#94a3b8] text-sm mb-4 leading-relaxed">
                  {type.description}
                </p>

                {/* Features */}
                <ul className="space-y-2 mb-6">
                  {type.features.map((feature, index) => (
                    <li key={index} className="flex items-center gap-2 text-[#64748b] text-sm">
                      <span className="text-[#3b82f6]">"</span>
                      {feature}
                    </li>
                  ))}
                </ul>

                {/* Button */}
                <button 
                  className="w-full py-3 border border-[#334155] rounded-lg text-[#94a3b8] text-sm font-medium hover:bg-[#1e293b] hover:text-white transition-all"
                  onClick={(e) => {
                    e.stopPropagation();
                    console.log('Start Challenge clicked for type:', type.id);
                    onSelectType(type.id);
                  }}
                >
                  Start Challenge
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ChallengeTypes;

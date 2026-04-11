import React from 'react';
import { Link } from 'react-router-dom';

const Landing = () => {
  return (
    <div className="min-h-screen bg-[#0a0a0a] flex flex-col">
      {/* Hero Section */}
      <div className="flex-1 flex items-center justify-center px-6 py-20">
        <div className="max-w-4xl mx-auto text-center">
          {/* Main Title */}
          <h1 className="text-7xl font-bold text-white mb-4 fade-in">
            PromptArena
          </h1>
          
          {/* Subtitle */}
          <p className="text-2xl text-[#64748b] mb-8 fade-in stagger-1">
            Battle of the Prompts
          </p>
          
          {/* Description */}
          <p className="text-[#94a3b8] text-lg mb-12 max-w-2xl mx-auto leading-relaxed fade-in stagger-2">
            Enter the arena where AI prompt engineers compete head-to-head. Craft the perfect prompt, challenge opponents, and let AI decide who reigns supreme.
          </p>
          
          {/* CTA Button */}
          <Link to="/battle" className="fade-in stagger-3">
            <button className="px-8 py-4 bg-white text-black font-semibold rounded-lg hover:bg-gray-100 transition-colors">
              Start Battle
            </button>
          </Link>
        </div>
      </div>

      {/* Battle Challenges Section */}
      <div className="px-6 pb-20">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-white text-center mb-12">Battle Challenges</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Challenge Card 1 */}
            <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6 hover:border-[#334155] transition-all">
              <div className="text-[#64748b] text-xs font-medium tracking-wider uppercase mb-3">
                TECHNICAL CHALLENGE
              </div>
              <h3 className="text-white font-bold text-xl mb-3">Debug Python Function</h3>
              <p className="text-[#94a3b8] text-sm mb-4 leading-relaxed">
                Write prompts to make AI debug and optimize Python functions with edge case handling and performance improvements.
              </p>
              <ul className="space-y-2 mb-6">
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  Code analysis and debugging
                </li>
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  Performance optimization
                </li>
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  Edge case identification
                </li>
              </ul>
              <button className="w-full py-3 border border-[#334155] rounded-lg text-[#94a3b8] text-sm font-medium hover:bg-[#1e293b] hover:text-white transition-all">
                Start Challenge
              </button>
            </div>

            {/* Challenge Card 2 */}
            <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6 hover:border-[#334155] transition-all">
              <div className="text-[#64748b] text-xs font-medium tracking-wider uppercase mb-3">
                LEGAL & COMPLIANCE
              </div>
              <h3 className="text-white font-bold text-xl mb-3">Contract Analysis</h3>
              <p className="text-[#94a3b8] text-sm mb-4 leading-relaxed">
                Craft prompts to analyze legal documents and extract key obligations in plain English for non-lawyers.
              </p>
              <ul className="space-y-2 mb-6">
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  Legal document analysis
                </li>
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  Plain language summaries
                </li>
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  Compliance checking
                </li>
              </ul>
              <button className="w-full py-3 border border-[#334155] rounded-lg text-[#94a3b8] text-sm font-medium hover:bg-[#1e293b] hover:text-white transition-all">
                Start Challenge
              </button>
            </div>

            {/* Challenge Card 3 */}
            <div className="bg-[#0f1419] border border-[#1e293b] rounded-2xl p-6 hover:border-[#334155] transition-all">
              <div className="text-[#64748b] text-xs font-medium tracking-wider uppercase mb-3">
                BUSINESS & MARKETING
              </div>
              <h3 className="text-white font-bold text-xl mb-3">Marketing Copy</h3>
              <p className="text-[#94a3b8] text-sm mb-4 leading-relaxed">
                Create prompts that generate compelling B2B marketing emails and content for technical audiences.
              </p>
              <ul className="space-y-2 mb-6">
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  B2B email generation
                </li>
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  Technical content creation
                </li>
                <li className="flex items-center gap-2 text-[#64748b] text-sm">
                  <span className="text-[#3b82f6]">›</span>
                  ROI-focused messaging
                </li>
              </ul>
              <button className="w-full py-3 border border-[#334155] rounded-lg text-[#94a3b8] text-sm font-medium hover:bg-[#1e293b] hover:text-white transition-all">
                Start Challenge
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Landing;

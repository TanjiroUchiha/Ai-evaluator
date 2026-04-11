import React, { useState, useEffect } from 'react';

const PromptBox = ({ 
  player, 
  onSubmit, 
  disabled = false,
  placeholder = "Write your prompt to instruct AI...",
  value = '',
  onChange,
  compact = false
}) => {
  const [prompt, setPrompt] = useState(value);
  
  useEffect(() => {
    setPrompt(value);
  }, [value]);
  
  const handleSubmit = () => {
    console.log('Submitting prompt for', player, ':', prompt);
    if (prompt.trim() && !disabled) {
      console.log('Calling onSubmit with:', prompt.trim());
      onSubmit(prompt.trim());
    }
  };
  
  const handleInputChange = (e) => {
    const newValue = e.target.value;
    setPrompt(newValue);
    if (onChange) {
      onChange(newValue);
    }
  };
  
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && e.ctrlKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const isPlayerA = player === 'Player A';
  
  return (
    <div className="flex flex-col h-full">
      {/* Text Area */}
      <div className="flex-1 mb-4">
        <textarea
          value={prompt}
          onChange={handleInputChange}
          onKeyDown={handleKeyPress}
          placeholder={placeholder}
          disabled={disabled}
          className="w-full h-full p-4 bg-[#0a0a0a] border border-[#1e293b] rounded-xl text-[#64748b] placeholder-[#475569] resize-none focus:outline-none focus:border-[#334155] transition-all disabled:opacity-50 disabled:cursor-not-allowed text-sm font-mono"
          style={{ minHeight: '200px' }}
        />
      </div>
      
      {/* Submit Button */}
      <button
        onClick={handleSubmit}
        disabled={disabled || !prompt.trim()}
        className={`w-full py-3 rounded-xl font-semibold text-sm transition-all ${
          disabled 
            ? 'bg-[#1e293b] text-[#64748b] cursor-not-allowed' 
            : isPlayerA 
              ? 'bg-gradient-to-r from-[#3b82f6] to-[#8b5cf6] text-white hover:opacity-90'
              : 'bg-gradient-to-r from-[#8b5cf6] to-[#ec4899] text-white hover:opacity-90'
        }`}
      >
        {disabled ? 'Submitted' : 'Submit Prompt'}
      </button>
    </div>
  );
};

export default PromptBox;

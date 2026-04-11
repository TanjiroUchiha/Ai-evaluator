import React from 'react';

const Card = ({ 
  children, 
  className = '', 
  padding = 'p-6',
  hover = false,
  glow = false 
}) => {
  const glowClass = glow ? 'card-glow' : 'bg-[#1a1a2e] border border-[#2d3561] rounded-2xl';
  const hoverClass = hover ? 'hover:border-[#667eea] hover-lift' : '';
  
  return (
    <div className={`${glowClass} ${padding} ${className} ${hoverClass}`}>
      {children}
    </div>
  );
};

export default Card;

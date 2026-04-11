import React from 'react';

const Button = ({ 
  children, 
  onClick, 
  disabled = false, 
  variant = 'primary',
  size = 'medium',
  fullWidth = false,
  className = ''
}) => {
  const variants = {
    primary: 'glow-button',
    secondary: 'bg-[#1a1a2e] text-white border border-[#2d3561] hover:border-[#667eea] hover:shadow-lg',
    danger: 'bg-gradient-to-r from-[#f5576c] to-[#f093fb] text-white hover:shadow-lg'
  };

  const sizes = {
    small: 'px-5 py-2.5 text-sm',
    medium: 'px-7 py-3 text-base',
    large: 'px-10 py-4 text-lg'
  };

  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`
        ${variants[variant]}
        ${sizes[size]}
        ${fullWidth ? 'w-full' : ''}
        ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
        rounded-xl font-semibold transition-all duration-400
        ${className}
      `}
    >
      {children}
    </button>
  );
};

export default Button;

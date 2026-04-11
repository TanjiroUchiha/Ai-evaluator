import React from 'react';

const Loader = ({ size = 'medium', text = 'Loading...' }) => {
  const sizeClasses = {
    small: 'w-4 h-4',
    medium: 'w-8 h-8',
    large: 'w-12 h-12'
  };
  
  return (
    <div className="flex flex-col items-center justify-center space-y-3">
      <div className={`loader ${sizeClasses[size]}`}></div>
      {text && (
        <p className="text-[#b8bcc8] text-sm text-center">
          {text}
        </p>
      )}
    </div>
  );
};

export default Loader;

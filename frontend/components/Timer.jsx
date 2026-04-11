import React, { useState, useEffect, useCallback } from 'react';

const Timer = ({ 
  initialTime = 60, 
  onTimeUp, 
  isActive = true,
  className = '' 
}) => {
  const [time, setTime] = useState(initialTime);
  const [isRunning, setIsRunning] = useState(isActive);
  
  useEffect(() => {
    setIsRunning(isActive);
  }, [isActive]);
  
  useEffect(() => {
    let interval = null;
    
    if (isRunning && time > 0) {
      interval = setInterval(() => {
        setTime((prevTime) => {
          if (prevTime <= 1) {
            setIsRunning(false);
            if (onTimeUp) {
              onTimeUp();
            }
            return 0;
          }
          return prevTime - 1;
        });
      }, 1000);
    } else if (time === 0 && isRunning) {
      setIsRunning(false);
      if (onTimeUp) {
        onTimeUp();
      }
    }
    
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [isRunning, time, onTimeUp]);
  
  const reset = useCallback(() => {
    setTime(initialTime);
    setIsRunning(false);
  }, [initialTime]);
  
  const start = useCallback(() => {
    setIsRunning(true);
  }, []);
  
  const pause = useCallback(() => {
    setIsRunning(false);
  }, []);
  
  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };
  
  const getTimeClass = () => {
    if (time <= 10) return 'timer-glow danger';
    if (time <= 20) return 'timer-glow warning';
    return 'timer-glow';
  };
  
  return (
    <div className={`text-center ${className}`}>
      <div className="text-5xl font-mono font-bold text-white tracking-wider">
        {formatTime(time)}
      </div>
    </div>
  );
};

export default Timer;

import React from 'react';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  glow?: 'blue' | 'violet' | 'cyan' | 'none';
}

export function Card({ children, className = '', glow = 'none' }: CardProps) {
  const glowClass = {
    blue: 'glow-blue',
    violet: 'glow-violet',
    cyan: 'glow-cyan',
    none: '',
  }[glow];

  return (
    <div
      className={`bg-[#111118] border border-[#2a2a3a] rounded-xl p-5 ${glowClass} ${className}`}
    >
      {children}
    </div>
  );
}

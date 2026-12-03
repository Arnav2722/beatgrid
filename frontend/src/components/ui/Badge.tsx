interface BadgeProps {
  children: React.ReactNode;
  color?: 'blue' | 'violet' | 'cyan' | 'green' | 'yellow' | 'red' | 'gray';
  className?: string;
}

export function Badge({ children, color = 'blue', className = '' }: BadgeProps) {
  const colors = {
    blue: 'bg-blue-500/20 text-blue-300 border-blue-500/30',
    violet: 'bg-violet-500/20 text-violet-300 border-violet-500/30',
    cyan: 'bg-cyan-500/20 text-cyan-300 border-cyan-500/30',
    green: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30',
    yellow: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
    red: 'bg-red-500/20 text-red-300 border-red-500/30',
    gray: 'bg-white/10 text-gray-300 border-white/20',
  };

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${colors[color]} ${className}`}
    >
      {children}
    </span>
  );
}

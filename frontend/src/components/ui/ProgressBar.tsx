interface ProgressBarProps {
  value: number; // 0-100
  color?: 'blue' | 'violet' | 'cyan' | 'green';
  label?: string;
  showPercent?: boolean;
  height?: 'sm' | 'md' | 'lg';
}

export function ProgressBar({
  value,
  color = 'blue',
  label,
  showPercent = true,
  height = 'md',
}: ProgressBarProps) {
  const colors = {
    blue: 'bg-blue-500',
    violet: 'bg-violet-500',
    cyan: 'bg-cyan-500',
    green: 'bg-emerald-500',
  };

  const heights = {
    sm: 'h-1',
    md: 'h-2',
    lg: 'h-3',
  };

  const pct = Math.max(0, Math.min(100, value));

  return (
    <div className="w-full">
      {(label || showPercent) && (
        <div className="flex justify-between items-center mb-1.5">
          {label && <span className="text-sm text-gray-400">{label}</span>}
          {showPercent && <span className="text-sm text-gray-300 font-mono">{pct}%</span>}
        </div>
      )}
      <div className={`w-full bg-[#2a2a3a] rounded-full overflow-hidden ${heights[height]}`}>
        <div
          className={`${heights[height]} ${colors[color]} rounded-full transition-all duration-300`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

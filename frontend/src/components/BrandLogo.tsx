import React from 'react';

export const BrandLogo: React.FC<{ light?: boolean; size?: 'sm' | 'md' | 'lg' }> = ({
  light = false,
  size = 'md',
}) => {
  const iconSize = size === 'sm' ? 'w-8 h-8' : size === 'lg' ? 'w-11 h-11' : 'w-9 h-9';
  const textSize = size === 'sm' ? 'text-lg' : size === 'lg' ? 'text-2xl' : 'text-xl';

  return (
    <div className="flex items-center gap-2.5 select-none">
      <div className={`${iconSize} rounded-xl bg-gradient-to-br from-electric-500 to-cyanaccent-500 flex items-center justify-center shadow-md shadow-electric-500/20`}>
        <svg viewBox="0 0 24 24" fill="none" className="w-5 h-5 text-white" stroke="currentColor" strokeWidth="2.2">
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 3L2 9l10 6 10-6-10-6z" />
          <path strokeLinecap="round" strokeLinejoin="round" d="M2 15l10 6 10-6" />
          <circle cx="12" cy="9" r="1.5" fill="currentColor" />
        </svg>
      </div>
      <div className="leading-tight">
        <span className={`font-bold tracking-tight ${textSize} ${light ? 'text-white' : 'text-navy-900'}`}>
          Campus<span className="text-electric-500">Fix</span>
        </span>
        <p className={`text-[10px] font-medium tracking-wider uppercase ${light ? 'text-slate-300' : 'text-slate-500'}`}>
          JNNCE Shivamogga
        </p>
      </div>
    </div>
  );
};

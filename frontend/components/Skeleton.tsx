'use client';

import React from 'react';

export const Skeleton: React.FC<{ style?: React.CSSProperties; className?: string }> = ({ style, className = '' }) => {
  return (
    <div
      className={`animate-gold-pulse bg-[#112240] rounded-lg border border-[#D4AF37]/10 ${className}`}
      style={style}
    />
  );
};

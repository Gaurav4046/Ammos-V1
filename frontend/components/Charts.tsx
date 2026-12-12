'use client';

import React from 'react';

interface ChartDataPoint {
  label: string;
  value: number;
}

interface BarChartProps {
  data: ChartDataPoint[];
  height?: number;
  color?: string;
}

export const BarChart: React.FC<BarChartProps> = ({ data, height = 200, color = '#D4AF37' }) => {
  const maxValue = Math.max(...data.map((d) => d.value), 1);

  return (
    <div className="w-full flex flex-col justify-end" style={{ height: `${height}px` }}>
      <div className="flex items-end justify-between gap-2 h-full pt-4 pb-2 px-2 border-b border-[#D4AF37]/20">
        {data.map((item, idx) => {
          const heightPercent = Math.max(10, Math.round((item.value / maxValue) * 100));

          return (
            <div key={idx} className="group relative flex-1 flex flex-col items-center h-full justify-end">
              {/* Tooltip */}
              <div className="absolute -top-9 px-2 py-1 bg-[#0D192E] border border-[#D4AF37]/50 rounded text-[10px] font-bold text-white opacity-0 group-hover:opacity-100 transition-opacity z-20 pointer-events-none whitespace-nowrap shadow-lg">
                {item.label}: ${item.value.toLocaleString('en-US')}
              </div>

              {/* Bar Container */}
              <div className="w-full max-w-[36px] bg-[#0F172A] rounded-t-md overflow-hidden h-full flex items-end">
                <div
                  className="w-full rounded-t-md transition-all duration-500 ease-out group-hover:brightness-125"
                  style={{
                    height: `${heightPercent}%`,
                    background: 'linear-gradient(180deg, #F5E5A3 0%, #D4AF37 50%, #AA7C11 100%)',
                    boxShadow: '0 0 12px rgba(212, 175, 55, 0.3)',
                  }}
                />
              </div>

              {/* X Axis Label */}
              <span className="text-[10px] font-semibold text-slate-400 mt-2 truncate w-full text-center group-hover:text-[#D4AF37]">
                {item.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const LineChart: React.FC<BarChartProps> = ({ data, height = 200 }) => {
  const gradientId = React.useId();
  const maxValue = Math.max(...data.map((d) => d.value), 1);
  const width = 500;
  const padding = 20;

  const points = data.map((d, idx) => {
    const x = padding + (idx / (data.length - 1)) * (width - padding * 2);
    const y = height - padding - (d.value / maxValue) * (height - padding * 2);
    return `${x},${y}`;
  });

  const pathD = `M ${points.join(' L ')}`;

  return (
    <div className="w-full relative overflow-hidden" style={{ height: `${height}px` }}>
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-full">
        <defs>
          <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#D4AF37" stopOpacity="0.4" />
            <stop offset="100%" stopColor="#D4AF37" stopOpacity="0.0" />
          </linearGradient>
        </defs>

        {/* Grid lines */}
        <line x1="0" y1={height / 2} x2={width} y2={height / 2} stroke="rgba(212, 175, 55, 0.1)" strokeDasharray="4" />

        {/* Path Fill */}
        <path
          d={`${pathD} L ${width - padding},${height - padding} L ${padding},${height - padding} Z`}
          fill={`url(#${gradientId})`}
        />

        {/* Main Line */}
        <path d={pathD} fill="none" stroke="#D4AF37" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />

        {/* Glowing Data Dots */}
        {data.map((d, idx) => {
          const x = padding + (idx / (data.length - 1)) * (width - padding * 2);
          const y = height - padding - (d.value / maxValue) * (height - padding * 2);

          return (
            <g key={idx} className="group cursor-pointer">
              <circle cx={x} cy={y} r="5" fill="#08111F" stroke="#D4AF37" strokeWidth="2.5" />
              <circle cx={x} cy={y} r="8" fill="#D4AF37" opacity="0.3" className="group-hover:opacity-80 transition-opacity" />
            </g>
          );
        })}
      </svg>
    </div>
  );
};

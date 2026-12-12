'use client';

import React, { useState, useEffect } from 'react';
import { Globe } from 'lucide-react';

export const CURRENCY_SYMBOLS: Record<string, string> = {
  USD: '$',
  INR: '₹',
  EUR: '€',
  GBP: '£',
  CAD: 'CA$',
  AUD: 'A$',
};

export const COUNTRY_CURRENCY_MAP: Record<string, string> = {
  INDIA: 'INR',
  IN: 'INR',
  USA: 'USD',
  US: 'USD',
  GERMANY: 'EUR',
  FRANCE: 'EUR',
  SPAIN: 'EUR',
  ITALY: 'EUR',
  UK: 'GBP',
  UNITED_KINGDOM: 'GBP',
  CANADA: 'CAD',
  AUSTRALIA: 'AUD',
};

export const inferCurrencyFromCountry = (country: string = ''): string => {
  const clean = country.toUpperCase().trim();
  return COUNTRY_CURRENCY_MAP[clean] || 'USD';
};

export const formatCurrency = (amount: number, currencyCode: string = 'USD'): string => {
  const symbol = CURRENCY_SYMBOLS[currencyCode] || '$';
  if (currencyCode === 'INR') {
    return `${symbol}${amount.toLocaleString('en-IN')}`;
  }
  return `${symbol}${amount.toLocaleString('en-US')}`;
};

export const CurrencySelector: React.FC = () => {
  const [currency, setCurrency] = useState('USD');

  useEffect(() => {
    const checkCurr = () => {
      const saved = localStorage.getItem('ammos_default_currency');
      if (saved) {
        setCurrency(saved);
      }
    };
    checkCurr();
    window.addEventListener('ammos_currency_changed', checkCurr);
    return () => window.removeEventListener('ammos_currency_changed', checkCurr);
  }, []);

  const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const newCurr = e.target.value;
    setCurrency(newCurr);
    localStorage.setItem('ammos_default_currency', newCurr);
    window.dispatchEvent(new Event('ammos_currency_changed'));
  };

  return (
    <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-[#0F172A] border border-[#D4AF37]/30 text-xs">
      <Globe className="w-3.5 h-3.5 text-[#D4AF37]" />
      <span className="text-[10px] text-slate-400 font-semibold uppercase tracking-wider hidden sm:inline">
        Currency:
      </span>
      <select
        value={currency}
        onChange={handleChange}
        className="bg-transparent text-white font-extrabold text-xs focus:outline-none cursor-pointer"
      >
        <option value="USD" className="bg-[#0F172A] text-white">$ USD</option>
        <option value="INR" className="bg-[#0F172A] text-white">₹ INR</option>
        <option value="EUR" className="bg-[#0F172A] text-white">€ EUR</option>
        <option value="GBP" className="bg-[#0F172A] text-white">£ GBP</option>
        <option value="CAD" className="bg-[#0F172A] text-white">CA$ CAD</option>
        <option value="AUD" className="bg-[#0F172A] text-white">A$ AUD</option>
      </select>
    </div>
  );
};

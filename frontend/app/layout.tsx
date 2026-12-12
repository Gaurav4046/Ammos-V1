import React from 'react';
import './globals.css';
import { AuthProvider } from '../context/AuthContext';

export const metadata = {
  title: 'AMMOS | YDB Enterprise AI Money Machine OS',
  description: 'Autonomous AI Agency Operating System by YDB — Executive Command & Intelligence Platform',
  keywords: 'YDB, AMMOS, AI Agency, Autonomous Software, AI Ops, CEO Command Center',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="bg-[#08111F] text-slate-100 min-h-screen antialiased selection:bg-[#D4AF37] selection:text-navy-950">
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}


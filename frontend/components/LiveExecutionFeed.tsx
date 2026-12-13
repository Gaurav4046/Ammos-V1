'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Terminal, Activity, AlertCircle, RefreshCw, CheckCircle, Wifi, WifiOff } from 'lucide-react';

import { getBackendWsHost } from '../utils/apiHost';

export interface ExecutionEvent {
  type: string;
  task_id: string;
  timestamp: string;
  status: string;
  message: string;
  progress: number;
  data?: Record<string, any>;
}

interface LiveExecutionFeedProps {
  taskId: string;
  token?: string;
  initialLogs?: string[];
}

export const LiveExecutionFeed: React.FC<LiveExecutionFeedProps> = ({ taskId, token, initialLogs = [] }) => {
  const [connectionStatus, setConnectionStatus] = useState<'CONNECTING' | 'CONNECTED' | 'RECONNECTING' | 'UNAVAILABLE'>('CONNECTING');
  const [events, setEvents] = useState<ExecutionEvent[]>([]);
  const [logs, setLogs] = useState<string[]>(initialLogs);
  const [progress, setProgress] = useState<number>(0);
  const [currentStatus, setCurrentStatus] = useState<string>('IDLE');

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectAttempts = useRef<number>(0);
  const maxReconnectAttempts = 5;
  const logContainerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    let isMounted = true;

    const connectWebSocket = () => {
      if (typeof window === 'undefined' || !('WebSocket' in window)) {
        setConnectionStatus('UNAVAILABLE');
        return;
      }

      setConnectionStatus(reconnectAttempts.current > 0 ? 'RECONNECTING' : 'CONNECTING');

      const authToken = token || localStorage.getItem('ammos_auth_token') || localStorage.getItem('access_token') || '';
      if (!authToken) {
        setConnectionStatus('UNAVAILABLE');
        setLogs((prev) => [
          ...prev,
          `[INFO] ${new Date().toLocaleTimeString()} - Real-time WebSocket stream requires authenticated session (Static Polling Active)`,
        ]);
        return;
      }
      const wsUrl = `${getBackendWsHost()}/ws/execution/${taskId}?token=${encodeURIComponent(authToken)}`;

      try {
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;


        ws.onopen = () => {
          if (!isMounted) return;
          setConnectionStatus('CONNECTED');
          reconnectAttempts.current = 0;
          const connLog = `[SYSTEM] ${new Date().toLocaleTimeString()} - WebSocket connected to task stream ${taskId}.`;
          setLogs((prev) => [...prev, connLog]);
        };

        ws.onmessage = (event) => {
          if (!isMounted) return;
          try {
            const data: ExecutionEvent = JSON.parse(event.data);
            if (data.type === 'pong') return;

            setEvents((prev) => [...prev.slice(-49), data]);
            if (data.progress !== undefined) setProgress(data.progress);
            if (data.status) setCurrentStatus(data.status);

            const timestamp = new Date(data.timestamp || Date.now()).toLocaleTimeString();
            const logLine = `[${data.status || 'EVENT'}] ${timestamp} - ${data.message || 'Execution progress update'}`;
            setLogs((prev) => [...prev.slice(-99), logLine]);
          } catch (err) {
            console.error('Failed to parse WebSocket message', err);
          }
        };

        ws.onerror = () => {
          if (!isMounted) return;
          console.warn('WebSocket error encountered');
        };

        ws.onclose = () => {
          if (!isMounted) return;
          wsRef.current = null;

          if (reconnectAttempts.current < maxReconnectAttempts) {
            reconnectAttempts.current += 1;
            setConnectionStatus('RECONNECTING');
            const timeout = Math.min(1000 * Math.pow(2, reconnectAttempts.current), 10000);
            setTimeout(() => {
              if (isMounted) connectWebSocket();
            }, timeout);
          } else {
            setConnectionStatus('UNAVAILABLE');
            setLogs((prev) => [...prev, `[WARNING] ${new Date().toLocaleTimeString()} - REAL-TIME FEED UNAVAILABLE (Static Polling Active)`]);
          }
        };
      } catch (err) {
        if (isMounted) setConnectionStatus('UNAVAILABLE');
      }
    };

    connectWebSocket();

    return () => {
      isMounted = false;
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [taskId, token]);

  // Auto-scroll logs to bottom
  useEffect(() => {
    if (logContainerRef.current) {
      logContainerRef.current.scrollTop = logContainerRef.current.scrollHeight;
    }
  }, [logs]);

  return (
    <div className="glass-card" style={{ padding: '1.25rem' }}>
      {/* Header & Status Indicator */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Terminal className="w-4 h-4 text-emerald-400" /> Real-Time Live Execution Feed
        </h3>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          {connectionStatus === 'CONNECTED' && (
            <span className="badge badge-success" style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <Wifi className="w-3 h-3" /> LIVE STREAM
            </span>
          )}
          {connectionStatus === 'CONNECTING' && (
            <span className="badge badge-info" style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <RefreshCw className="w-3 h-3 animate-spin" /> CONNECTING
            </span>
          )}
          {connectionStatus === 'RECONNECTING' && (
            <span className="badge badge-warning" style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <RefreshCw className="w-3 h-3 animate-spin" /> RECONNECTING
            </span>
          )}
          {connectionStatus === 'UNAVAILABLE' && (
            <span className="badge badge-danger" style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', background: '#3b1219', color: '#f87171' }}>
              <WifiOff className="w-3 h-3" /> REAL-TIME FEED UNAVAILABLE
            </span>
          )}
        </div>
      </div>

      {/* Dynamic Progress Bar */}
      <div style={{ marginBottom: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '0.35rem' }}>
          <span>Execution Status: <strong style={{ color: 'var(--text-primary)' }}>{currentStatus}</strong></span>
          <span>{progress.toFixed(1)}%</span>
        </div>
        <div style={{ width: '100%', height: '8px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', overflow: 'hidden' }}>
          <div
            style={{
              width: `${progress}%`,
              height: '100%',
              background: 'linear-gradient(90deg, #10b981 0%, #3b82f6 100%)',
              transition: 'width 0.4s ease-in-out'
            }}
          />
        </div>
      </div>

      {/* Terminal Log Output */}
      <div
        ref={logContainerRef}
        style={{
          background: '#090d16',
          padding: '0.85rem 1rem',
          borderRadius: '8px',
          border: '1px solid var(--border-subtle)',
          fontFamily: 'JetBrains Mono, monospace',
          fontSize: '0.75rem',
          color: '#10b981',
          maxHeight: '220px',
          overflowY: 'auto'
        }}
      >
        {logs.length === 0 ? (
          <p style={{ color: '#6b7280', fontStyle: 'italic' }}>Waiting for execution events...</p>
        ) : (
          logs.map((log, idx) => (
            <p key={idx} style={{ marginBottom: '0.25rem', wordBreak: 'break-word' }}>
              {log}
            </p>
          ))
        )}
      </div>
    </div>
  );
};

import { useEffect, useRef, useCallback } from 'react';

const WS_BASE = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000';

interface UseWebSocketOptions {
  onMessage: (data: unknown) => void;
  onOpen?: () => void;
  onClose?: () => void;
  onError?: (e: Event) => void;
}

export function useWebSocket(mixId: number | null, options: UseWebSocketOptions) {
  const wsRef = useRef<WebSocket | null>(null);
  const optionsRef = useRef(options);
  optionsRef.current = options;

  const connect = useCallback(() => {
    if (!mixId) return;
    const ws = new WebSocket(`${WS_BASE}/ws/mixes/${mixId}`);
    wsRef.current = ws;

    ws.onopen = () => optionsRef.current.onOpen?.();
    ws.onmessage = (e) => {
      try {
        const data = JSON.parse(e.data);
        optionsRef.current.onMessage(data);
      } catch {
        // ignore parse errors
      }
    };
    ws.onclose = () => optionsRef.current.onClose?.();
    ws.onerror = (e) => optionsRef.current.onError?.(e);
  }, [mixId]);

  useEffect(() => {
    connect();
    return () => {
      wsRef.current?.close();
      wsRef.current = null;
    };
  }, [connect]);

  const sendPing = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send('ping');
    }
  }, []);

  return { sendPing };
}

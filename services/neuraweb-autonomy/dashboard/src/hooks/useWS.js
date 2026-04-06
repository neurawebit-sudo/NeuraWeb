import { useEffect, useRef } from 'react';
import { connectWS } from '../utils/api';

export function useWS(onMessage) {
  const wsRef = useRef(null);
  const cbRef = useRef(onMessage);
  cbRef.current = onMessage;

  useEffect(() => {
    wsRef.current = connectWS((msg) => cbRef.current(msg));
    return () => { if (wsRef.current) wsRef.current.close(); };
  }, []);
}

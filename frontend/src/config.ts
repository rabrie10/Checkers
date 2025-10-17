// Environment configuration for API and WebSocket URLs
const getApiUrl = () => {
  // In production (Railway), use the current domain
  if (window.location.hostname !== 'localhost') {
    return window.location.origin;
  }
  // In development, use localhost
  return 'http://localhost:8000';
};

const getWebSocketUrl = () => {
  // In production (Railway), use WSS with current domain
  if (window.location.hostname !== 'localhost') {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    return `${protocol}//${window.location.host}`;
  }
  // In development, use WS with localhost
  return 'ws://localhost:8000';
};

export const API_URL = getApiUrl();
export const WS_URL = getWebSocketUrl();
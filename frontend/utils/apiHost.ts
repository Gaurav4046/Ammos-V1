/**
 * AMMOS Frontend - Dynamic API Host Utility
 * Dynamically resolves the backend host address (localhost vs LAN IP) based on current browser location.
 * Allows phones and external LAN devices (e.g., http://192.168.1.13:3000) to communicate seamlessly with the backend API.
 */

export const getBackendHost = (): string => {
  if (typeof window !== 'undefined' && window.location && window.location.hostname) {
    const { hostname, protocol, port } = window.location;

    // 1. Check for custom runtime backend override in localStorage
    const customBackend = localStorage.getItem('ammos_backend_url');
    if (customBackend) return customBackend;

    // 2. Check for build-time environment variable
    if (process.env.NEXT_PUBLIC_BACKEND_URL) {
      return process.env.NEXT_PUBLIC_BACKEND_URL;
    }

    // 3. Check if accessing via Localhost or Private LAN IPv4 address
    const isLocalOrLan =
      hostname === 'localhost' ||
      hostname === '127.0.0.1' ||
      hostname === '0.0.0.0' ||
      /^192\.168\./.test(hostname) ||
      /^10\./.test(hostname) ||
      /^172\.(1[6-9]|2[0-9]|3[0-1])\./.test(hostname);

    if (isLocalOrLan) {
      return `http://${hostname}:8000`;
    }

    // 4. Remote HTTPS domain or tunnel (e.g. Cloudflare Tunnel, Ngrok, custom domain)
    if (protocol === 'https:') {
      return port ? `https://${hostname}:${port}` : `https://${hostname}`;
    }

    return `http://${hostname}:8000`;
  }
  return process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
};

export const getBackendWsHost = (): string => {
  if (typeof window !== 'undefined' && window.location && window.location.hostname) {
    const { hostname, protocol, port } = window.location;

    // 1. Check for custom runtime WS override in localStorage
    const customWs = localStorage.getItem('ammos_ws_url');
    if (customWs) return customWs;

    // 2. Check for build-time environment variable
    if (process.env.NEXT_PUBLIC_WS_URL) {
      return process.env.NEXT_PUBLIC_WS_URL;
    }

    // 3. Check if accessing via Localhost or Private LAN IPv4 address
    const isLocalOrLan =
      hostname === 'localhost' ||
      hostname === '127.0.0.1' ||
      hostname === '0.0.0.0' ||
      /^192\.168\./.test(hostname) ||
      /^10\./.test(hostname) ||
      /^172\.(1[6-9]|2[0-9]|3[0-1])\./.test(hostname);

    if (isLocalOrLan) {
      return `ws://${hostname}:8000`;
    }

    // 4. Remote HTTPS domain or tunnel -> Upgrade transport to secure wss:
    const wsProtocol = protocol === 'https:' ? 'wss:' : 'ws:';
    return port ? `${wsProtocol}//${hostname}:${port}` : `${wsProtocol}//${hostname}`;
  }
  return process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000';
};


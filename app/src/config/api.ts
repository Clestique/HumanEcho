// API Configuration for different environments
export const API_CONFIG = {
  // Development - use localhost for web development
  development: {
    baseUrl: 'http://localhost:8000',
  },
  // Testing - use your computer's IP for mobile testing
  testing: {
    baseUrl: 'http://10.0.0.241:8000',
  },
  // Production - use your production server URL
  production: {
    baseUrl: 'https://your-production-server.com',
  },
};

// Get the current environment
const getEnvironment = () => {
  // You can set this via environment variables or build configuration
  if (__DEV__) {
    // For mobile testing, use the IP address
    // Change this to 'development' to use localhost for web development
    return 'testing';
  }
  return 'production';
};

// Export the current API configuration
export const getApiConfig = () => {
  const env = getEnvironment();
  return API_CONFIG[env as keyof typeof API_CONFIG];
};

// For easy access to base URL
export const API_BASE_URL = getApiConfig().baseUrl;

// Derive WebSocket base URL from HTTP base URL
export const WS_BASE_URL = (() => {
  try {
    const url = new URL(API_BASE_URL);
    const protocol = url.protocol === 'https:' ? 'wss:' : 'ws:';
    return `${protocol}//${url.host}`;
  } catch (e) {
    // Fallback: naive replacement
    if (API_BASE_URL.startsWith('https://')) return API_BASE_URL.replace('https://', 'wss://');
    if (API_BASE_URL.startsWith('http://')) return API_BASE_URL.replace('http://', 'ws://');
    return API_BASE_URL;
  }
})();
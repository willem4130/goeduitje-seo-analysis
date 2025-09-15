/** @type {import('next').NextConfig} */
const nextConfig = {
  // Environment variables
  env: {
    NEXT_PUBLIC_API_BASE_URL: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8888',
    NEXT_PUBLIC_FRONTEND_URL: process.env.NEXT_PUBLIC_FRONTEND_URL || 'http://localhost:3000',
  },

  // Output configuration for Vercel deployment
  output: 'standalone',

  // Base path for deployment under /calendar route
  basePath: process.env.NODE_ENV === 'production' ? '/calendar' : '',

  // Asset prefix for production
  assetPrefix: process.env.NODE_ENV === 'production' ? '/calendar' : '',

  // Trailing slash handling
  trailingSlash: false,

  // Image optimization
  images: {
    unoptimized: true, // Required for static exports
    domains: ['localhost'],
  },

  // API rewrites for development
  async rewrites() {
    if (process.env.NODE_ENV === 'development') {
      return [
        // Exclude database API routes from proxy - these run locally in Next.js
        {
          source: '/api/content/:path*',
          destination: 'http://localhost:8888/api/:path*',
        },
        {
          source: '/api/calendar/:path*',
          destination: 'http://localhost:8888/api/:path*',
        },
        {
          source: '/api/analytics/:path*',
          destination: 'http://localhost:8888/api/:path*',
        },
        // Keep database API routes local - handled by Next.js API routes
        // /api/database/* routes will not be proxied
      ];
    }
    return [];
  },

  // Headers for CORS and security
  async headers() {
    return [
      {
        source: '/api/:path*',
        headers: [
          {
            key: 'Access-Control-Allow-Origin',
            value: process.env.NODE_ENV === 'production'
              ? process.env.NEXT_PUBLIC_FRONTEND_URL || '*'
              : '*'
          },
          {
            key: 'Access-Control-Allow-Methods',
            value: 'GET, POST, PUT, DELETE, OPTIONS',
          },
          {
            key: 'Access-Control-Allow-Headers',
            value: 'X-Requested-With, Content-Type, Authorization',
          },
        ],
      },
    ];
  },

  // Webpack configuration
  webpack: (config, { isServer }) => {
    if (!isServer) {
      config.resolve.fallback = {
        ...config.resolve.fallback,
        fs: false,
        net: false,
        tls: false,
      };
    }
    return config;
  },

  // Experimental features
  experimental: {
    serverComponentsExternalPackages: [],
  },
}

module.exports = nextConfig
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  agentRules: false,
  // The browser only talks to this site, which passes /api requests on to the Python API.
  async rewrites() {
    const api = process.env.API_URL ?? "http://127.0.0.1:8000";
    return [{ source: "/api/:path*", destination: `${api}/:path*` }];
  },
};

export default nextConfig;

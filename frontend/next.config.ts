import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  // No framework name in response headers (nothing technical reaches the browser).
  poweredByHeader: false,
};

export default nextConfig;

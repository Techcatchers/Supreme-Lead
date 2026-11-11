import type { NextConfig } from "next";
@@IF backend@@
import { PHASE_DEVELOPMENT_SERVER } from "next/constants";
@@ENDIF@@

// Static export: `next build` writes out/, served from object storage behind a CDN (docs/guidelines/frontend.md §5).
@@IF backend@@
export default function config(phase: string): NextConfig {
  return {
    output: "export",
    trailingSlash: true, // about/index.html, which bucket hosting serves for /about/
    images: { unoptimized: true },
    reactStrictMode: true,
    poweredByHeader: false,
    // In the cloud the CDN routes /api/* to the API; locally `next dev` proxies it, so it stays same-origin.
    ...(phase === PHASE_DEVELOPMENT_SERVER && {
      skipTrailingSlashRedirect: true, // /api/* must reach the API unchanged
      rewrites: async () => [
        {
          source: "/api/:path*",
          destination: `${process.env.API_BASE_URL ?? "http://localhost:8000"}/api/:path*`,
        },
      ],
    }),
  };
}
@@ENDIF@@
@@IF !backend@@
const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true, // about/index.html, which bucket hosting serves for /about/
  images: { unoptimized: true },
  reactStrictMode: true,
  poweredByHeader: false,
};

export default nextConfig;
@@ENDIF@@

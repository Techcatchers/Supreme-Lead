# syntax=docker/dockerfile:1
# Local dev only: the site is a static export (web/out/) served from a CDN, so there is no production web image.
# Pinned by tag and digest, as a tag can be re-pointed; the weekly dependency PRs move the digest.
FROM node:26.15.1-alpine@sha256:5f34ae846dc28d3666d2929d94301a3cf79ca946c36f467525ee869dfb171e33 AS dev
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
COPY package.json package-lock.json ./
RUN npm ci
EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--hostname", "0.0.0.0"]

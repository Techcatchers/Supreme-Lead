# syntax=docker/dockerfile:1
# Local dev only: the site is a static export (web/out/) served from a CDN, so there is no production web image.
FROM node:26.15.1-alpine AS dev
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
COPY package.json package-lock.json ./
RUN npm ci
EXPOSE 3000
CMD ["npm", "run", "dev", "--", "--hostname", "0.0.0.0"]

ARG NODE_IMAGE=node:22-alpine

FROM ${NODE_IMAGE} AS builder
WORKDIR /app

# Set build-time environment variable
ARG COPILOT_AGENT_URL=http://video-agent:9915
ENV COPILOT_AGENT_URL=${COPILOT_AGENT_URL}

# Copy dependency manifests separately for better cache reuse
COPY package.json package-lock.json ./

# Install dependencies (npm install is more lenient than npm ci)
RUN npm install --prefer-offline --no-audit --no-fund

# Copy the remaining source files
COPY . .

# Build the Astro site (server output)
RUN npm run build

FROM ${NODE_IMAGE} AS production
WORKDIR /app
ENV NODE_ENV=production

# Install only runtime dependencies
COPY package.json package-lock.json ./
RUN npm install --prefer-offline --no-audit --no-fund --omit=dev

# Copy the built server bundle
COPY --from=builder /app/dist ./dist

ENV HOST=0.0.0.0
ENV PORT=80
EXPOSE 80

CMD ["node", "./dist/server/entry.mjs"]

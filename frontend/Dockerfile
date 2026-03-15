FROM node:20-alpine AS builder
WORKDIR /app

# Copy package files first for better layer caching
COPY package.json package-lock.json* ./

# Use npm install with legacy peer deps to avoid resolution issues
RUN npm install --legacy-peer-deps --prefer-offline 2>/dev/null || npm install --legacy-peer-deps

# Copy source
COPY . .

# Build
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]

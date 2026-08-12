# ==============================================================================
# Stage 1: Build Next.js Static Frontend
# ==============================================================================
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend

# Install dependencies based on lockfile
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

# Copy frontend source code and build static export (frontend/out)
COPY frontend/ ./
RUN npm run build

# ==============================================================================
# Stage 2: Production Python Backend & Single-Server Runner
# ==============================================================================
FROM python:3.12-slim AS runner

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install backend dependencies
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

# Copy backend application code
COPY backend/ /app/backend/

# Copy Excel Dataset to root workspace directory
COPY QSR_Agentic_Insights_Dataset.xlsx /app/QSR_Agentic_Insights_Dataset.xlsx

# Copy statically exported frontend from Stage 1 into /app/frontend/out
COPY --from=frontend-builder /app/frontend/out /app/frontend/out

# Set Environment Variables
ENV PYTHONPATH=/app/backend
ENV PORT=8000
ENV HOST=0.0.0.0
ENV ENV=production

EXPOSE 8000

# Set working directory to backend root so uvicorn loads app.main:app smoothly
WORKDIR /app/backend

# Run Uvicorn server with dynamic PORT environment variable binding
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

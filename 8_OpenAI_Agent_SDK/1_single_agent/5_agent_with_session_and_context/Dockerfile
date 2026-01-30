# Dockerfile for Redis
# This provides a Redis instance for session storage

FROM redis:7.4-alpine

# Expose Redis default port
EXPOSE 6379

# Use the default Redis configuration
# Redis will run in the foreground by default

# Health check to ensure Redis is running
HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=3 \
    CMD redis-cli ping || exit 1

# Start Redis server
CMD ["redis-server", "--appendonly", "yes"]

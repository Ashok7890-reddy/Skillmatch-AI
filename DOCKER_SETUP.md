# Docker Setup Guide for SkillMatch AI

This guide explains how to run SkillMatch AI using Docker and Docker Compose.

## Prerequisites

- Docker Engine 20.10 or higher
- Docker Compose 2.0 or higher

## Quick Start

### Production Deployment

1. **Clone the repository and navigate to the project directory**

2. **Create environment file**
   ```bash
   cp .env.docker.example .env
   ```

3. **Edit the .env file and update the values** (especially passwords and secret keys)

4. **Build and start all services**
   ```bash
   docker-compose up -d
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000
   - API Health Check: http://localhost:5000/health

6. **View logs**
   ```bash
   docker-compose logs -f
   ```

7. **Stop all services**
   ```bash
   docker-compose down
   ```

### Development Mode

For development with hot-reload:

1. **Create environment file**
   ```bash
   cp .env.docker.example .env
   ```

2. **Start development environment**
   ```bash
   docker-compose -f docker-compose.dev.yml up
   ```

3. **Access the application**
   - Frontend: http://localhost:3000 (with hot-reload)
   - Backend API: http://localhost:5000 (with auto-restart)

## Architecture

The Docker setup includes three main services:

### 1. Database (PostgreSQL)
- Image: `postgres:16-alpine`
- Port: 5432 (configurable)
- Data persistence via Docker volume

### 2. Backend (Python/Flask)
- Built from `./backend/Dockerfile`
- Port: 5000 (configurable)
- Includes all NLP models and dependencies
- Volumes for uploads, cache, and exports

### 3. Frontend (React/Nginx)
- Built from `./frontend/Dockerfile`
- Port: 3000 (configurable)
- Served via Nginx with optimized configuration
- Proxies API requests to backend

## Configuration

### Environment Variables

Edit the `.env` file to configure:

**Database:**
- `POSTGRES_DB`: Database name (default: skillmatch)
- `POSTGRES_USER`: Database user (default: skillmatch_user)
- `POSTGRES_PASSWORD`: Database password (CHANGE THIS!)
- `POSTGRES_PORT`: Database port (default: 5432)

**Backend:**
- `BACKEND_PORT`: Backend API port (default: 5000)
- `FLASK_ENV`: Flask environment (production/development)
- `SECRET_KEY`: Flask secret key (CHANGE THIS!)
- `MAX_CONTENT_LENGTH`: Max upload size in bytes (default: 16MB)

**Frontend:**
- `FRONTEND_PORT`: Frontend port (default: 3000)

## Docker Commands

### Build Services
```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build backend
docker-compose build frontend
```

### Start Services
```bash
# Start all services in detached mode
docker-compose up -d

# Start specific service
docker-compose up -d backend

# Start with logs visible
docker-compose up
```

### Stop Services
```bash
# Stop all services
docker-compose stop

# Stop and remove containers
docker-compose down

# Stop and remove containers, volumes, and images
docker-compose down -v --rmi all
```

### View Logs
```bash
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View logs for specific service
docker-compose logs -f backend
```

### Execute Commands in Containers
```bash
# Access backend shell
docker-compose exec backend sh

# Access database shell
docker-compose exec database psql -U skillmatch_user -d skillmatch

# Run Python commands in backend
docker-compose exec backend python -c "print('Hello')"
```

### Health Checks
```bash
# Check service status
docker-compose ps

# Check backend health
curl http://localhost:5000/health

# Check frontend health
curl http://localhost:3000/health
```

## Data Persistence

### Volumes

The following Docker volumes are created for data persistence:

- `postgres_data`: PostgreSQL database files
- `backend_data`: Backend application data
- `./backend/uploads`: Uploaded resume files (bind mount)
- `./backend/cache`: Cached embeddings and models (bind mount)
- `./backend/exports`: Generated reports (bind mount)

### Backup Database

```bash
# Create backup
docker-compose exec database pg_dump -U skillmatch_user skillmatch > backup.sql

# Restore backup
docker-compose exec -T database psql -U skillmatch_user skillmatch < backup.sql
```

## Troubleshooting

### Container won't start

1. Check logs:
   ```bash
   docker-compose logs backend
   ```

2. Verify environment variables:
   ```bash
   docker-compose config
   ```

3. Rebuild the image:
   ```bash
   docker-compose build --no-cache backend
   ```

### Database connection issues

1. Ensure database is healthy:
   ```bash
   docker-compose ps database
   ```

2. Check database logs:
   ```bash
   docker-compose logs database
   ```

3. Verify connection string in backend logs

### Port conflicts

If ports are already in use, update the `.env` file:
```
FRONTEND_PORT=8080
BACKEND_PORT=8000
POSTGRES_PORT=5433
```

### Out of disk space

Remove unused Docker resources:
```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a --volumes
```

## Performance Optimization

### Production Optimizations

The production Dockerfiles include:

1. **Multi-stage builds**: Reduces final image size
2. **Layer caching**: Optimizes build times
3. **Minimal base images**: Uses Alpine Linux where possible
4. **Gzip compression**: Enabled in Nginx
5. **Static asset caching**: Configured in Nginx
6. **Health checks**: Automatic container health monitoring

### Resource Limits

Add resource limits in `docker-compose.yml`:

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

## Security Considerations

1. **Change default passwords**: Update all passwords in `.env`
2. **Use secrets**: For production, use Docker secrets instead of environment variables
3. **Network isolation**: Services communicate via internal Docker network
4. **Non-root users**: Consider running containers as non-root users
5. **Regular updates**: Keep base images and dependencies updated

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Build and Push Docker Images

on:
  push:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build images
        run: docker-compose build
      
      - name: Run tests
        run: docker-compose run backend pytest
      
      - name: Push to registry
        run: |
          docker tag skillmatch-backend:latest registry.example.com/skillmatch-backend:latest
          docker push registry.example.com/skillmatch-backend:latest
```

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [PostgreSQL Docker Hub](https://hub.docker.com/_/postgres)
- [Nginx Docker Hub](https://hub.docker.com/_/nginx)

## Support

For issues or questions:
1. Check the logs: `docker-compose logs -f`
2. Review this documentation
3. Check Docker and Docker Compose versions
4. Ensure all prerequisites are met

# Docker Quick Reference

## 🚀 Quick Start

### First Time Setup
```bash
# 1. Copy environment template
cp .env.docker.example .env

# 2. Edit .env and update passwords
nano .env  # or use your preferred editor

# 3. Start the application
docker-compose up -d
```

### Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000
- **Health Check**: http://localhost:5000/health

## 📋 Common Commands

### Using Docker Compose

| Command | Description |
|---------|-------------|
| `docker-compose up -d` | Start all services (detached) |
| `docker-compose up` | Start with logs visible |
| `docker-compose down` | Stop all services |
| `docker-compose restart` | Restart all services |
| `docker-compose logs -f` | View logs (follow mode) |
| `docker-compose ps` | Show running containers |
| `docker-compose build` | Rebuild images |
| `docker-compose pull` | Pull latest images |

### Using Makefile (Easier!)

| Command | Description |
|---------|-------------|
| `make up` | Start production mode |
| `make up-dev` | Start development mode |
| `make down` | Stop all services |
| `make logs` | View all logs |
| `make logs-backend` | View backend logs only |
| `make logs-frontend` | View frontend logs only |
| `make restart` | Restart all services |
| `make build` | Rebuild all images |
| `make clean` | Remove everything |
| `make ps` | Show container status |
| `make health` | Check service health |
| `make backup` | Backup database |

### Using Quick Start Scripts

**Linux/Mac:**
```bash
chmod +x docker-start.sh
./docker-start.sh
```

**Windows:**
```cmd
docker-start.bat
```

## 🔧 Development Mode

Start with hot-reload for both frontend and backend:

```bash
# Using docker-compose
docker-compose -f docker-compose.dev.yml up

# Using Makefile
make up-dev
```

Changes to source code will automatically reload!

## 🗄️ Database Operations

### Access Database Shell
```bash
docker-compose exec database psql -U skillmatch_user -d skillmatch
```

### Backup Database
```bash
# Using docker-compose
docker-compose exec database pg_dump -U skillmatch_user skillmatch > backup.sql

# Using Makefile
make backup
```

### Restore Database
```bash
# Using docker-compose
docker-compose exec -T database psql -U skillmatch_user skillmatch < backup.sql

# Using Makefile
make restore FILE=backups/backup_20231114_120000.sql
```

## 🐛 Debugging

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f database

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Access Container Shell
```bash
# Backend
docker-compose exec backend sh

# Frontend
docker-compose exec frontend sh

# Database
docker-compose exec database sh
```

### Check Container Status
```bash
docker-compose ps
```

### Restart Specific Service
```bash
docker-compose restart backend
docker-compose restart frontend
```

## 🧹 Cleanup

### Stop and Remove Containers
```bash
docker-compose down
```

### Remove Containers and Volumes
```bash
docker-compose down -v
```

### Remove Everything (including images)
```bash
docker-compose down -v --rmi all

# Or using Makefile
make clean
```

### Clean Docker System
```bash
# Remove unused containers
docker container prune

# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Remove everything unused
docker system prune -a --volumes
```

## 🔍 Troubleshooting

### Port Already in Use
Edit `.env` file and change ports:
```env
FRONTEND_PORT=8080
BACKEND_PORT=8000
POSTGRES_PORT=5433
```

### Container Won't Start
```bash
# Check logs
docker-compose logs backend

# Rebuild without cache
docker-compose build --no-cache backend

# Remove and recreate
docker-compose down
docker-compose up -d
```

### Database Connection Issues
```bash
# Check database is running
docker-compose ps database

# Check database logs
docker-compose logs database

# Restart database
docker-compose restart database
```

### Out of Disk Space
```bash
# Check disk usage
docker system df

# Clean up
docker system prune -a --volumes
```

## 📊 Monitoring

### Check Service Health
```bash
# Using curl
curl http://localhost:5000/health
curl http://localhost:3000/health

# Using Makefile
make health
```

### View Resource Usage
```bash
docker stats
```

### Check Container Details
```bash
docker-compose ps
docker inspect skillmatch-backend
```

## 🔐 Security

### Update Passwords
Edit `.env` file:
```env
POSTGRES_PASSWORD=your_secure_password_here
SECRET_KEY=your_random_secret_key_here
```

### Restart After Changes
```bash
docker-compose down
docker-compose up -d
```

## 📚 More Information

- **Comprehensive Guide**: See [DOCKER_SETUP.md](DOCKER_SETUP.md)
- **Implementation Details**: See [DOCKER_FILES_SUMMARY.md](DOCKER_FILES_SUMMARY.md)
- **Project README**: See [README.md](README.md)

## 🆘 Getting Help

1. Check logs: `docker-compose logs -f`
2. Review [DOCKER_SETUP.md](DOCKER_SETUP.md) troubleshooting section
3. Verify Docker installation: `docker --version`
4. Check container status: `docker-compose ps`
5. Rebuild if needed: `docker-compose build --no-cache`

## 🎯 Quick Tips

- Use `make` commands for convenience
- Always check logs when something fails
- Use development mode for coding
- Backup database before major changes
- Keep Docker and Docker Compose updated
- Don't commit `.env` file to git

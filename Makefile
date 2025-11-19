.PHONY: help build up down restart logs clean test backup restore

# Default target
help:
	@echo "SkillMatch AI - Docker Commands"
	@echo "================================"
	@echo "make build          - Build all Docker images"
	@echo "make up             - Start all services (production)"
	@echo "make up-dev         - Start all services (development)"
	@echo "make down           - Stop all services"
	@echo "make restart        - Restart all services"
	@echo "make logs           - View logs from all services"
	@echo "make logs-backend   - View backend logs"
	@echo "make logs-frontend  - View frontend logs"
	@echo "make logs-db        - View database logs"
	@echo "make clean          - Remove all containers, volumes, and images"
	@echo "make test           - Run backend tests"
	@echo "make shell-backend  - Access backend container shell"
	@echo "make shell-db       - Access database shell"
	@echo "make backup         - Backup database"
	@echo "make restore        - Restore database from backup"
	@echo "make ps             - Show running containers"
	@echo "make health         - Check service health"

# Build all images
build:
	docker-compose build

# Start services in production mode
up:
	docker-compose up -d
	@echo "Services started!"
	@echo "Frontend: http://localhost:3000"
	@echo "Backend: http://localhost:5000"

# Start services in development mode
up-dev:
	docker-compose -f docker-compose.dev.yml up
	@echo "Development services started!"
	@echo "Frontend: http://localhost:3000 (with hot-reload)"
	@echo "Backend: http://localhost:5000 (with auto-restart)"

# Stop all services
down:
	docker-compose down

# Restart all services
restart:
	docker-compose restart

# View logs from all services
logs:
	docker-compose logs -f

# View backend logs
logs-backend:
	docker-compose logs -f backend

# View frontend logs
logs-frontend:
	docker-compose logs -f frontend

# View database logs
logs-db:
	docker-compose logs -f database

# Clean up everything
clean:
	docker-compose down -v --rmi all
	@echo "All containers, volumes, and images removed"

# Run backend tests
test:
	docker-compose exec backend pytest

# Access backend shell
shell-backend:
	docker-compose exec backend sh

# Access database shell
shell-db:
	docker-compose exec database psql -U skillmatch_user -d skillmatch

# Backup database
backup:
	@mkdir -p backups
	docker-compose exec database pg_dump -U skillmatch_user skillmatch > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Database backed up to backups/"

# Restore database (usage: make restore FILE=backups/backup_20231114_120000.sql)
restore:
	@if [ -z "$(FILE)" ]; then echo "Usage: make restore FILE=backups/backup_file.sql"; exit 1; fi
	docker-compose exec -T database psql -U skillmatch_user skillmatch < $(FILE)
	@echo "Database restored from $(FILE)"

# Show running containers
ps:
	docker-compose ps

# Check service health
health:
	@echo "Checking service health..."
	@curl -s http://localhost:5000/health || echo "Backend: DOWN"
	@curl -s http://localhost:3000/health || echo "Frontend: DOWN"
	@docker-compose exec database pg_isready -U skillmatch_user -d skillmatch || echo "Database: DOWN"

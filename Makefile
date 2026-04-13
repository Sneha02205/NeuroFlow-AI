.PHONY: help build up down logs shell-backend shell-frontend seed test

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Build all Docker images
	docker-compose build

up: ## Start all services
	docker-compose up -d

down: ## Stop all services
	docker-compose down

logs: ## Show logs from all services
	docker-compose logs -f

shell-backend: ## Open shell in backend container
	docker-compose exec backend /bin/bash

shell-frontend: ## Open shell in frontend container
	docker-compose exec frontend /bin/sh

seed: ## Seed database with sample data
	docker-compose exec backend python scripts/seed_data.py

test: ## Run backend tests
	docker-compose exec backend pytest

clean: ## Remove all containers and volumes
	docker-compose down -v
	-docker rmi $$(docker images -q "containerized*")

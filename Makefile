.PHONY: build up down logs rebuild clean-db

build:
	docker-compose build

up:
	docker-compose up

down:
	docker-compose down

logs:
	docker-compose logs -f

rebuild: down build up

clean-db:
	docker-compose down -v

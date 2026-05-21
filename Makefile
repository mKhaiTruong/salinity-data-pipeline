setup:
	mkdir -p artifacts
	cp .env.example .env

up:
	mkdir -p artifacts
	docker compose up -d

build:
	docker compose build

run:
	python scripts/flow_test.py

down:
	docker compose down

.PHONY: setup up build run down
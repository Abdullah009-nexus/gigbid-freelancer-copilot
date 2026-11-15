.PHONY: dev test eval seed demo lint

dev:
	uvicorn apps.api.main:app --reload

test:
	pytest

eval:
	python -m evals.runners.smoke

seed:
	python -m apps.api.seed

demo:
	@echo "Run 'make dev' and 'cd apps/web && npm run dev' in separate terminals."

lint:
	ruff check apps agent mcp_servers tests

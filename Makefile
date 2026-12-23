PYTHON ?= python
CONFIG ?= configs/config.yaml

.PHONY: install lint format test train predict api dashboard clean

install:
	$(PYTHON) -m pip install -r requirements-dev.txt
	$(PYTHON) -m pip install -e . --no-deps

lint:
	ruff check .
	black --check .

format:
	ruff check --fix .
	black .

test:
	pytest

train:
	$(PYTHON) scripts/train.py --config $(CONFIG)

predict:
	$(PYTHON) scripts/predict.py --config $(CONFIG)

api:
	uvicorn src.api.main:app --reload

dashboard:
	streamlit run dashboard/app.py

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache
.PHONY: setup data train evaluate test reports dashboard api lint notebooks screenshots clean

VENV := .venv/bin

setup:
	python3.12 -m venv .venv
	$(VENV)/pip install --upgrade pip
	$(VENV)/pip install -r requirements.txt

data:
	$(VENV)/python scripts/download_data.py
	$(VENV)/python scripts/build_dataset.py
	$(VENV)/python scripts/generate_sample_templates.py

train:
	$(VENV)/python scripts/train_models.py

evaluate:
	$(VENV)/python scripts/evaluate_models.py
	$(VENV)/python scripts/run_explainability.py

test:
	$(VENV)/python -m pytest tests/ -v
	$(VENV)/ruff check .

notebooks:
	$(VENV)/jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb

reports:
	$(VENV)/python scripts/generate_technical_report.py
	$(VENV)/python scripts/generate_executive_summary.py

screenshots:
	$(VENV)/python scripts/capture_screenshots.py

dashboard:
	$(VENV)/streamlit run app.py

api:
	$(VENV)/uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cache

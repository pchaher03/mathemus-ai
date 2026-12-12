# Development environment

backend

```bash
# 1. Create the virtual environment
python3 -m venv .venv

# 2. Activate the virtual environment
source .venv/bin/activate

# 3. Install dependencies
pip install -r src/mathema/requirements-dev.txt

uvicorn --app-dir src/mathema/app main:app --reload
```

frontend

```bash
cd frontend
npm install
npm run dev
```
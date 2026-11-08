# VOLUNTR Step 6 test snapshot

This is an in-progress test snapshot of the VOLUNTR Flask + SQLite app. Steps 1-6 of docs/PLAN.md are implemented in this copy; Steps 7-11 are not complete, so this is not the final system.

Download the ZIP in this folder, extract it, and from the extracted project root run:

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -t .
```

The full suite ran 143 tests and finished OK on the developer machine for this snapshot. Use Python 3.15. The tests create temporary SQLite databases and use synthetic ZIP fixtures.

To start the local app:

```powershell
$env:SECRET_KEY = 'local-development-only-change-me'
python -m flask --app wsgi init-db
python -m flask --app wsgi seed-demo
python -m flask --app wsgi run
```

Open http://127.0.0.1:5000. The demo password is Demo-Pass-2026. Demo matching may need a ZIP-centroid CSV loaded with flask load-zips --file PATH because the production Census dataset has not been selected yet; see docs/OPEN_QUESTIONS.md.

Use a copy for experiments. This snapshot is not ready for real volunteer data or production deployment.

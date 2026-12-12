# AI production support
Educational prototype; synthetic logs only.
Python 3.10+, standard library. Set GEMINI_API_KEY in environment, optionally GEMINI_MODEL (default gemini-2.5-flash). Run python app.py and open http://127.0.0.1:8000. APP_DB selects SQLite file.
POST /create (title,logs), /analyze (id), /decide (id,actor,approved,reason); GET /report.
Pipeline: rule classification, log findings, lexical retrieval from three seeded knowledge documents, Gemini JSON generation, schema/citation checks, human review. No remediation execution. SLA measures time to recommendation approval, not incident resolution.
Run python -m unittest -v engine test_support for deterministic tests with injected fake model. Run python live_smoke.py with a valid API key for actual provider verification. GitHub Actions live job requires repository secret GEMINI_API_KEY and fails if absent.
Limitations: lexical RAG, fixed orchestration rather than autonomous multi-agent planning, no semantic faithfulness evaluation, no authenticated reviewer identities, no formal regulatory validation. Never submit sensitive production logs to external models.

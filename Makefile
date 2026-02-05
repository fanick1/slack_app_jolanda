.PHONY: setup backend client test-tts test-ws clean

# Setup virtual environment and install deps
setup:
	python -m venv .venv
	.venv/bin/pip install -r requirements-backend.txt -r requirements-client.txt

# Start the Slack backend
backend:
	python -m backend.main

# Start the client (for local testing)
client:
	python -m client.main

# Test TTS standalone
test-tts:
	python -c "import asyncio; from backend.tts_service import synthesize; print(f'Generated {len(asyncio.run(synthesize(\"Hello world\")))} bytes')"

# Test WebSocket connection
test-ws:
	@echo "Connect with: websocat ws://localhost:8765"

# Clean up generated files
clean:
	rm -rf .venv __pycache__ backend/__pycache__ client/__pycache__

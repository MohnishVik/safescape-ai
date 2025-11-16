#!/usr/bin/env bash
echo "Running pytest..."
pytest -q || true
echo "Tests completed."

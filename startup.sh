#!/bin/bash

python setup_vector_store.py

uvicorn src.api:app --host 0.0.0.0 --port 8000

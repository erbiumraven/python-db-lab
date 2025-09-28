#!/bin/sh
set -e

export PYTHONPATH=/app
MARKER_FILE=/data/tmp/.data_imported

if [ ! -f "$MARKER_FILE" ]; then
    echo "Installing dependencies..."
    pip install --no-cache-dir -r /app/requirements.txt

    echo "Importing data into Postgres..."
    python /app/scripts/seed_postgress_db.py

    touch "$MARKER_FILE"
    echo "Data import completed. Marker created."
else
    echo "Data already imported. Skipping."
fi
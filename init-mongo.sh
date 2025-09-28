#!/bin/bash
set -e

echo "Import customers.json into MongoDB..."

mongoimport \
  --username "$MONGO_INITDB_ROOT_USERNAME" \
  --password "$MONGO_INITDB_ROOT_PASSWORD" \
  --authenticationDatabase admin \
  --db mydb \
  --collection customers \
  --file /docker-entrypoint-initdb.d/customers.json \
  --jsonArray \
  --drop

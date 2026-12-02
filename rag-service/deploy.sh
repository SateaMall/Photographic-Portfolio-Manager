#!/bin/bash
# Deploys the AI assistant on the server: new code and docs, re-index, quality gate, release.
# Run by Jenkins after each push to main (stage "Deploy AI assistant"), as the ubuntu user:
#   sudo -H -u ubuntu /usr/bin/bash /home/ubuntu/Photographic-Portfolio-Manager/rag-service/deploy.sh
# It can also be run by hand on the server with the same command, or as ubuntu: bash rag-service/deploy.sh
#
# Everything is inside main(): bash reads the whole function before running it, so the
# "git pull" below can safely update this very file while it runs.
set -euo pipefail

main() {
  cd /home/ubuntu/Photographic-Portfolio-Manager
  git pull --ff-only

  echo "== 1. Build the image (code + knowledge base), shared by the API and the indexer"
  docker compose build rag

  echo "== 2. Re-embed only the documents that changed (does nothing when none changed)"
  docker compose run --rm rag-ingest

  echo "== 3. Quality gate: stop here if retrieval got worse (the running API is not replaced)"
  docker compose run --rm -e EVAL_MIN_HIT_RATE=0.90 rag python eval_retrieval.py

  echo "== 4. Release the new API and wait until it answers"
  docker compose up -d rag
  for attempt in $(seq 1 20); do
    if curl -fsS http://127.0.0.1:8000/health; then
      echo
      return 0
    fi
    sleep 3
  done
  echo "The rag API did not become healthy in time" >&2
  return 1
}

main "$@"
exit

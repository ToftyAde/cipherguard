#!/usr/bin/env bash
set -euo pipefail
cd cipherguard/app/assets
openssl req -x509 -newkey rsa:2048 -keyout server.key -out server.crt -nodes -subj "/CN=localhost" -days 1
openssl s_server -accept 4443 -cert server.crt -key server.key -www

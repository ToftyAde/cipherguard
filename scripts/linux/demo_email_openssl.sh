#!/usr/bin/env bash
set -euo pipefail
PLAIN="cipherguard/app/assets/sample/sample.txt"
PUB="cipherguard/app/assets/keys/recipient_pub.pem"
PRIV="cipherguard/app/assets/keys/recipient_priv.pem"
mkdir -p cipherguard/app/assets/keys cipherguard/app/outputs

if [ ! -f "$PUB" ]; then
  openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$PRIV"
  openssl rsa -in "$PRIV" -pubout -out "$PUB"
fi
openssl pkeyutl -encrypt -pubin -inkey "$PUB" -in "$PLAIN" -out cipherguard/app/outputs/sample.enc
openssl pkeyutl -decrypt -inkey "$PRIV" -in cipherguard/app/outputs/sample.enc -out cipherguard/app/outputs/sample.dec.txt

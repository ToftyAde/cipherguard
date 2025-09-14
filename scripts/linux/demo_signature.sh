#!/usr/bin/env bash
set -euo pipefail
PLAIN="cipherguard/app/assets/sample/sample.txt"
SPRIV="cipherguard/app/assets/keys/sender_priv.pem"
SPUB="cipherguard/app/assets/keys/sender_pub.pem"
mkdir -p cipherguard/app/assets/keys cipherguard/app/outputs

if [ ! -f "$SPUB" ]; then
  openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out "$SPRIV"
  openssl rsa -in "$SPRIV" -pubout -out "$SPUB"
fi
openssl dgst -sha256 -sign "$SPRIV" -out cipherguard/app/outputs/sample.sig "$PLAIN"
openssl dgst -sha256 -verify "$SPUB" -signature cipherguard/app/outputs/sample.sig "$PLAIN"

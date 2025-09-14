#!/usr/bin/env bash
set -euo pipefail
# Hybrid demo — symmetric for bulk, key material stored in files
mkdir -p cipherguard/app/outputs cipherguard/app/assets/sample
# generate key & iv
head -c 32 /dev/urandom | xxd -p -c 256 > cipherguard/app/outputs/aes.key
head -c 12 /dev/urandom | xxd -p -c 256 > cipherguard/app/outputs/aes.iv
# encrypt a sample file (this is just a placeholder; replace with a big file if desired)
echo "Hello Hybrid" > cipherguard/app/assets/sample/bigfile.txt
openssl enc -aes-256-cbc -K "$(cat cipherguard/app/outputs/aes.key)" -iv "$(cat cipherguard/app/outputs/aes.iv)"   -in cipherguard/app/assets/sample/bigfile.txt -out cipherguard/app/outputs/hybrid_cipher.aes

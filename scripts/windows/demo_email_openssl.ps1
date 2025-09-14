# demo_email_openssl.ps1
# Encrypt/Decrypt sample using OpenSSL (paths expect running from repo root)
$Plain = "cipherguard/app/assets/sample/sample.txt"
$Pub   = "cipherguard/app/assets/keys/recipient_pub.pem"
$Priv  = "cipherguard/app/assets/keys/recipient_priv.pem"

if (!(Test-Path $Pub)) {
  openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out cipherguard/app/assets/keys/recipient_priv.pem
  openssl rsa -in cipherguard/app/assets/keys/recipient_priv.pem -pubout -out cipherguard/app/assets/keys/recipient_pub.pem
}
openssl pkeyutl -encrypt -pubin -inkey $Pub -in $Plain -out cipherguard/app/outputs/sample.enc
openssl pkeyutl -decrypt -inkey $Priv -in cipherguard/app/outputs/sample.enc -out cipherguard/app/outputs/sample.dec.txt

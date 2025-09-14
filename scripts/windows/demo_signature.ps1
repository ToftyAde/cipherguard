# demo_signature.ps1
$Plain = "cipherguard/app/assets/sample/sample.txt"
$SPriv = "cipherguard/app/assets/keys/sender_priv.pem"
$SPub  = "cipherguard/app/assets/keys/sender_pub.pem"
if (!(Test-Path $SPub)) {
  openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out $SPriv
  openssl rsa -in $SPriv -pubout -out $SPub
}
openssl dgst -sha256 -sign $SPriv -out cipherguard/app/outputs/sample.sig $Plain
openssl dgst -sha256 -verify $SPub -signature cipherguard/app/outputs/sample.sig $Plain

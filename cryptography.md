---
name: ctf-cryptography
description: "CTF modern cryptography skill. Covers hash identification and cracking (MD5/SHA/NTLM/bcrypt), RSA attacks (small e, common modulus, Wiener, Fermat, factordb), AES/ECB/CBC pitfalls, XOR and one-time-pad reuse, PEM/certificate parsing, JWT tampering, and encoding-vs-encryption disambiguation. Use when a flag involves keys, PEM blocks, big integers (n/e/c), hashes, or the prompt names an algorithm like RSA/AES/XOR."
---

# Modern cryptography

Distinguish **encoding** (reversible, no key → `encodings.md`) from **encryption**
(needs key/attack). Hashes are one-way (crack/lookup, don't "decrypt").

## Hashes — identify then attack
```bash
hashid 'HASH'            # or hash-identifier
# Length guide: 32 hex=MD5/NTLM, 40=SHA1, 64=SHA256, 128=SHA512
```
- **Lookup first** for common ones: search the hash on crackstation.net / Google.
- Crack:
```bash
hashcat -m 0    hash.txt rockyou.txt            # MD5   (-m 100 SHA1, -m 1000 NTLM, -m 1400 SHA256, -m 3200 bcrypt)
john --format=raw-md5 --wordlist=rockyou.txt hash.txt
```
- Rules for mangling: `hashcat -m 0 hash.txt rockyou.txt -r rules/best64.rule`.

## RSA — the CTF workhorse
Given `n, e, c`. Recognise the weakness:
```bash
python3 - <<'PYEOF'
# small-e / cube-root (e=3, no padding, small m) - replace c with your actual ciphertext int
from gmpy2 import iroot
c = 12345   # <- paste the challenge's c here
m, exact = iroot(c, 3)
if exact:
    from Crypto.Util.number import long_to_bytes
    print(long_to_bytes(int(m)))
else:
    print("not a perfect cube - try RsaCtfTool instead")
PYEOF
```
- **Factor small n:** paste `n` into **factordb.com**; or `sympy.factorint(n)`.
- **Fermat** (p,q close): `factor` when |p−q| small.
- **Wiener** (e very large / d small): use `owiener` / RsaCtfTool.
- **Common modulus** (same n, two e, gcd(e1,e2)=1): combine ciphertexts.
- **One tool to rule them all:**
```bash
python3 RsaCtfTool.py --publickey key.pub --uncipher c   # tries many attacks
```
- Reconstruct message: `long_to_bytes(m)` (`from Crypto.Util.number import long_to_bytes`).

## PEM / keys / certs
```bash
openssl rsa    -in key.pem -text -noout        # private key params
openssl x509   -in cert.pem -text -noout       # cert (SANs, CN, dates — sometimes the flag)
openssl asn1parse -in blob.der -inform der
```

## AES pitfalls
- **ECB** = identical plaintext blocks → identical ciphertext blocks (spot repeats;
  "ECB penguin"). Byte-at-a-time ECB decryption if you control input.
- **CBC** = bit-flipping / padding-oracle attacks; IV reuse leaks.
- Decrypt with known key/IV:
```bash
python3 - <<'PYEOF'
from Crypto.Cipher import AES
print(AES.new(bytes.fromhex('KEYHEX'), AES.MODE_CBC, bytes.fromhex('IVHEX')).decrypt(bytes.fromhex('CTHEX')))
PYEOF
```

## XOR / one-time-pad
- Single/repeating key → see `classical-ciphers.md` (`xortool`).
- **OTP key reuse** (same key, two messages): `c1 ^ c2 = m1 ^ m2` → crib-drag to recover both.

## JWT
```bash
# Decode (it's just base64url JSON — see encodings.md)
# Attacks: alg=none, weak HMAC secret (crack with hashcat -m 16500), key confusion RS256->HS256
hashcat -m 16500 jwt.txt rockyou.txt
```

## Gotchas
- Don't try to "crack" a hash that's actually the flag itself — read the prompt.
- Big integer that's actually ASCII in disguise: `long_to_bytes(n)` sometimes *is* the flag.
- Check factordb before spending time on a factoring attack — someone may have solved n already.

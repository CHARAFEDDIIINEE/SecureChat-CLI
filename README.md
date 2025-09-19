# SecureChat - End-to-End Encrypted Messaging (CLI)


SecureChat is a local, file-based simulation of an end-to-end encrypted messaging system. It uses
RSA for key exchange (encrypting per-message AES keys) and AES-GCM for authenticated symmetric encryption.


## Features
- Generate RSA keypairs per user
- Send encrypted messages (hybrid RSA+AES scheme)
- Read and decrypt your inbox


## Quickstart
1. Install requirements:
```bash
pip install -r requirements.txt
```
2. Generate keys:
```bash
python securechat.py genkeys --user alice
python securechat.py genkeys --user bob
```
3. Send & read messages:
```bash
python securechat.py send --from alice --to bob --message "Hello Bob"
python securechat.py read --user bob
```



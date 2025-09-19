import argparse, json, os
from utils import generate_rsa_keypair, encrypt_message, decrypt_message

MESSAGES_DIR = "messages"
os.makedirs(MESSAGES_DIR, exist_ok=True)

def send_message(sender: str, receiver: str, text: str):
    payload = encrypt_message(text, receiver)
    inbox_file = f"{MESSAGES_DIR}/{receiver}_inbox.json"

    if os.path.exists(inbox_file):
        with open(inbox_file, "r") as f:
            inbox = json.load(f)
    else:
        inbox = []

    inbox.append({"from": sender, **payload})

    with open(inbox_file, "w") as f:
        json.dump(inbox, f, indent=2)

    print(f"[+] Message sent from {sender} to {receiver}")

def read_messages(user: str):
    inbox_file = f"{MESSAGES_DIR}/{user}_inbox.json"
    if not os.path.exists(inbox_file):
        print("No messages.")
        return
    with open(inbox_file, "r") as f:
        inbox = json.load(f)

    if not inbox:
        print("No messages.")
        return

    print(f"📨 Messages for {user}:")
    for msg in inbox:
        plaintext = decrypt_message(msg, user)
        print(f"From {msg['from']}: {plaintext}")

def main():
    parser = argparse.ArgumentParser(description="SecureChat CLI")
    sub = parser.add_subparsers(dest="cmd")

    g = sub.add_parser("    s")
    g.add_argument("--user", required=True)

    s = sub.add_parser("send")
    s.add_argument("--from", dest="sender", required=True)
    s.add_argument("--to", dest="receiver", required=True)
    s.add_argument("--message", required=True)

    r = sub.add_parser("read")
    r.add_argument("--user", required=True)

    args = parser.parse_args()

    if args.cmd == "genkeys":
        generate_rsa_keypair(args.user)
        print(f"[+] RSA keys generated for {args.user}")

    elif args.cmd == "send":
        send_message(args.sender, args.receiver, args.message)

    elif args.cmd == "read":
        read_messages(args.user)

    else:
        parser.print_help()

if __name__ == "__main__":
    main()

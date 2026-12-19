import argparse
import hashlib
import hmac
import json
import secrets
import socketserver
import threading
from pathlib import Path


def password_record(password):
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 200_000
    )
    return {"salt": salt.hex(), "hash": digest.hex()}


def password_matches(password, record):
    salt = bytes.fromhex(record["salt"])
    expected = bytes.fromhex(record["hash"])
    actual = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 200_000
    )
    return hmac.compare_digest(actual, expected)


class ChatServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address, account_file):
        super().__init__(address, ChatHandler)
        self.account_file = account_file
        self.lock = threading.RLock()
        self.accounts = self.load_accounts()
        self.sessions = {}
        self.clients = set()

    def load_accounts(self):
        if not self.account_file.exists():
            return {}
        return json.loads(self.account_file.read_text(encoding="utf-8"))

    def save_accounts(self):
        temporary = self.account_file.with_suffix(self.account_file.suffix + ".tmp")
        temporary.write_text(json.dumps(self.accounts, indent=2), encoding="utf-8")
        temporary.replace(self.account_file)

    def create_session(self, username):
        token = secrets.token_urlsafe(32)
        self.sessions[token] = username
        return token

    def username_for_token(self, token):
        if not isinstance(token, str):
            return None
        with self.lock:
            return self.sessions.get(token)


class ChatHandler(socketserver.StreamRequestHandler):
    def setup(self):
        super().setup()
        self.send_lock = threading.Lock()
        self.username = None

    def send(self, data):
        payload = (json.dumps(data, ensure_ascii=False) + "\n").encode("utf-8")
        with self.send_lock:
            self.connection.sendall(payload)

    def handle(self):
        try:
            while True:
                line = self.rfile.readline()
                if not line:
                    return
                request = None
                try:
                    request = json.loads(line)
                    if not isinstance(request, dict):
                        raise ValueError
                    response = self.dispatch(request)
                except (ValueError, TypeError, OSError):
                    response = {"ok": False, "error": "Invalid request."}
                self.send(response)
                action = request.get("action") if isinstance(request, dict) else None
                if action == "subscribe" and response.get("ok"):
                    with self.server.lock:
                        self.server.clients.add(self)
                elif action == "unsubscribe":
                    with self.server.lock:
                        self.server.clients.discard(self)
        except (OSError, ConnectionError):
            pass
        finally:
            with self.server.lock:
                self.server.clients.discard(self)

    def dispatch(self, request):
        action = request.get("action")
        if action == "create_account":
            return self.create_account(request)
        if action == "login":
            return self.login(request)
        if action == "subscribe":
            username = self.server.username_for_token(request.get("token"))
            if not username:
                return {"ok": False, "error": "Invalid session."}
            self.username = username
            return {"ok": True}
        if action == "send_message":
            return self.send_message(request)
        if action == "unsubscribe":
            self.username = None
            return {"ok": True}
        return {"ok": False, "error": "Unknown action."}

    def create_account(self, request):
        username = request.get("username")
        password = request.get("password")
        if not isinstance(username, str) or not isinstance(password, str):
            return {"ok": False, "error": "Invalid username or password."}
        username = username.strip()
        if not 1 <= len(username) <= 24:
            return {"ok": False, "error": "Username must be 1-24 characters."}
        if not 1 <= len(password) <= 128:
            return {"ok": False, "error": "Password must be 1-128 characters."}
        with self.server.lock:
            if username in self.server.accounts:
                return {"ok": False, "error": "That username is taken."}
            self.server.accounts[username] = password_record(password)
            try:
                self.server.save_accounts()
            except OSError:
                del self.server.accounts[username]
                return {"ok": False, "error": "Could not save the account."}
            token = self.server.create_session(username)
        return {"ok": True, "username": username, "token": token}

    def login(self, request):
        username = request.get("username")
        password = request.get("password")
        if not isinstance(username, str) or not isinstance(password, str):
            return {"ok": False, "error": "Invalid username or password."}
        username = username.strip()
        with self.server.lock:
            record = self.server.accounts.get(username)
            if not record or not password_matches(password, record):
                return {"ok": False, "error": "Wrong username or password."}
            token = self.server.create_session(username)
        return {"ok": True, "username": username, "token": token}

    def send_message(self, request):
        username = self.server.username_for_token(request.get("token"))
        if not username:
            return {"ok": False, "error": "Invalid session."}
        message = request.get("message")
        if not isinstance(message, str):
            return {"ok": False, "error": "Invalid message."}
        message = message.strip()
        if not 1 <= len(message) <= 280:
            return {"ok": False, "error": "Message must be 1-280 characters."}
        payload = {"type": "message", "username": username, "message": message}
        with self.server.lock:
            targets = list(self.server.clients)
        for client in targets:
            try:
                client.send(payload)
            except OSError:
                with self.server.lock:
                    self.server.clients.discard(client)
        return {"ok": True}


def main():
    parser = argparse.ArgumentParser(description="Random Game Hub chat server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--accounts", type=Path, default=Path("accounts.json"))
    args = parser.parse_args()
    with ChatServer((args.host, args.port), args.accounts) as server:
        print(f"Chat server listening on {args.host}:{args.port}")
        server.serve_forever()


if __name__ == "__main__":
    main()

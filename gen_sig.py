import hmac, hashlib

secret = b"my_super_secret_123"
body   = b'{"action":"opened","number":312677,"pull_request":{"number":312677,"title":"Test","body":"Test"},"repository":{"full_name":"microsoft/vscode"}}'

sig = "sha256=" + hmac.new(secret, body, hashlib.sha256).hexdigest()
print(sig)
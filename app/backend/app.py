"""LogixPay-API. Cuenta única y datos ficticios para TI3062."""
import os
from hmac import compare_digest

from flask import Flask, jsonify, request
from itsdangerous import BadData, URLSafeTimedSerializer

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8192
user = os.environ["LOGIN_USER"]
password = os.environ["LOGIN_PASSWORD"]
key = os.environ["SIGNING_KEY"]
if not user or len(password) < 16 or len(key) < 32 or password == key:
    raise RuntimeError("Configuración de autenticación insuficiente")
tokens = URLSafeTimedSerializer(key, salt="logixpay-v1")
TTL = 900


@app.after_request
def protect(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.get("/health")
def health():
    return jsonify(service="LogixPay-API", status="ok")


@app.post("/api/v1/auth/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not all(
        isinstance(data.get(k), str) for k in ("username", "password")
    ):
        return jsonify(error="Se requieren username y password"), 400
    valid_user = compare_digest(data["username"].encode(), user.encode())
    valid_password = compare_digest(data["password"].encode(), password.encode())
    if not (valid_user and valid_password):
        return jsonify(error="Credenciales incorrectas"), 401
    return jsonify(access_token=tokens.dumps(user), token_type="Bearer", expires_in=TTL)


@app.get("/api/v1/liquidaciones")
def liquidaciones():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    try:
        if scheme.lower() == "bearer" and tokens.loads(token, max_age=TTL) == user:
            return jsonify(liquidaciones=[
                {"periodo": "2026-11", "liquido_clp": 825000},
                {"periodo": "2026-10", "liquido_clp": 810000},
            ])
    except BadData:
        pass
    return jsonify(error="Acceso no autorizado"), 401, {"WWW-Authenticate": "Bearer"}

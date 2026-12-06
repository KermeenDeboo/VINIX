
import sqlite3
import json
import socket
import ipaddress

import requests

from datetime import datetime
from urllib.parse import urlparse, urljoin

from flask import Flask, render_template, request, jsonify


app = Flask(__name__)

DATABASE = "webshield.db"


# -----------------------------------
# DATABASE
# -----------------------------------

def init_db():
    with sqlite3.connect(DATABASE) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                score INTEGER NOT NULL,
                issues INTEGER NOT NULL,
                scan_date TEXT NOT NULL,
                checks TEXT DEFAULT '{}',
                server TEXT DEFAULT 'Not disclosed'
            )
        """)

        columns = [
            row[1]
            for row in conn.execute("PRAGMA table_info(scans)")
        ]

        if "checks" not in columns:
            conn.execute(
                "ALTER TABLE scans ADD COLUMN checks TEXT DEFAULT '{}'"
            )

        if "server" not in columns:
            conn.execute(
                "ALTER TABLE scans ADD COLUMN server TEXT DEFAULT 'Not disclosed'"
            )


# -----------------------------------
# URL VALIDATION
# -----------------------------------

def validate_url(url):

    if not isinstance(url, str) or not url or len(url) > 2048:
        raise ValueError("Please enter a valid website URL.")

    parsed = urlparse(url)

    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.port not in (None, 443)
    ):
        raise ValueError("Please enter a valid HTTPS website URL.")

    host = parsed.hostname.lower()

    if host == "localhost" or host.endswith(".local"):
        raise ValueError("Local websites cannot be scanned.")

    try:
        addresses = {
            item[4][0]
            for item in socket.getaddrinfo(host, 443)
        }

        if not addresses:
            raise ValueError("Website address could not be resolved.")

        for address in addresses:
            if not ipaddress.ip_address(address).is_global:
                raise ValueError(
                    "Private or restricted network addresses cannot be scanned."
                )

    except socket.gaierror:
        raise ValueError("Website address could not be resolved.")

    return host


# -----------------------------------
# WEBSITE SECURITY SCANNER
# -----------------------------------

def scan_website(url):

    host = validate_url(url)

    current_url = url
    response = None

    for _ in range(6):

        current_host = validate_url(current_url)

        if current_host != host:
            raise ValueError(
                "Redirects to another website are not allowed."
            )

        response = requests.get(
            current_url,
            timeout=10,
            allow_redirects=False,
            headers={
                "User-Agent": "WebShield-Security-Checker/1.0"
            }
        )

        if response.is_redirect:

            location = response.headers.get("Location")

            if not location:
                raise ValueError("Invalid redirect response.")

            current_url = urljoin(current_url, location)
            continue

        break

    else:
        raise ValueError("Too many redirects.")

    headers = response.headers

    # Collect security headers

    checks = {
        "HTTPS Connection": current_url.startswith("https://"),

        "Content-Security-Policy":
            "Content-Security-Policy" in headers,

        "X-Frame-Options":
            "X-Frame-Options" in headers,

        "X-Content-Type-Options":
            "X-Content-Type-Options" in headers,

        "Strict-Transport-Security":
            "Strict-Transport-Security" in headers,

        "Referrer-Policy":
            "Referrer-Policy" in headers
    }

    # Cookie security attributes

    cookie_headers = response.raw.headers.getlist("Set-Cookie")

    if cookie_headers:

        cookie_text = " ".join(cookie_headers).lower()

        checks["Secure Cookie Attributes"] = all(
            attribute in cookie_text
            for attribute in ["secure", "httponly", "samesite"]
        )

    else:
        checks["Secure Cookie Attributes"] = None

    applicable_checks = [
        value for value in checks.values()
        if value is not None
    ]

    passed = sum(
        value is True
        for value in applicable_checks
    )

    total_checks = len(applicable_checks)

    score = round((passed / total_checks) * 100) if total_checks else 0

    issues = total_checks - passed

    return {
        "url": url,
        "score": score,
        "issues": issues,
        "checks": checks,
        "server": headers.get("Server", "Not disclosed")
    }


# -----------------------------------
# HOME AND DASHBOARD
# -----------------------------------

@app.route("/")
def home():

    with sqlite3.connect(DATABASE) as conn:

        conn.row_factory = sqlite3.Row

        history = conn.execute("""
            SELECT *
            FROM scans
            ORDER BY id DESC
        """).fetchall()

        total = len(history)

        issues = sum(
            item["issues"] for item in history
        )

        selected_id = request.args.get(
            "scan_id",
            type=int
        )

        if selected_id:

            selected = conn.execute("""
                SELECT *
                FROM scans
                WHERE id = ?
            """, (selected_id,)).fetchone()

        else:

            selected = history[0] if history else None

    selected_result = None

    if selected:

        try:
            checks = json.loads(selected["checks"] or "{}")
        except (TypeError, json.JSONDecodeError):
            checks = {}

        selected_result = {
            "id": selected["id"],
            "url": selected["url"],
            "score": selected["score"],
            "issues": selected["issues"],
            "scan_date": selected["scan_date"],
            "checks": checks,
            "server": selected["server"]
        }

    return render_template(
        "index.html",
        history=history,
        total=total,
        issues=issues,
        selected_result=selected_result
    )


# -----------------------------------
# SCAN API
# -----------------------------------

@app.route("/scan", methods=["POST"])
def scan():

    data = request.get_json(silent=True) or {}

    url = data.get("url", "").strip()

    try:

        result = scan_website(url)

        scan_date = datetime.now().strftime(
            "%d-%m-%Y %H:%M"
        )

        with sqlite3.connect(DATABASE) as conn:

            cursor = conn.execute("""
                INSERT INTO scans
                (url, score, issues, scan_date, checks, server)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                result["url"],
                result["score"],
                result["issues"],
                scan_date,
                json.dumps(result["checks"]),
                result["server"]
            ))

            scan_id = cursor.lastrowid

        result["id"] = scan_id
        result["scan_date"] = scan_date

        return jsonify(result)

    except (
        ValueError,
        requests.RequestException,
        OSError
    ) as error:

        return jsonify({
            "error": str(error)
        }), 400


# -----------------------------------
# START APPLICATION
# -----------------------------------

init_db()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )

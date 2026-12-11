"""
Sakshi's Demo Login Website
---------------------------
A beginner-friendly login page using only Python's built-in libraries.
No Flask or other Python packages are required.

How to run:
  1. Open a terminal in this file's folder.
  2. Run: python app.py
  3. Open: http://127.0.0.1:8000

Demo only: this is not a production authentication system.
It does not store real user accounts or passwords.
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
from http.cookies import SimpleCookie
from urllib.parse import parse_qs
import secrets
import html

HOST = "127.0.0.1"
PORT = 8000
ACTIVE_SESSIONS = set()

PAGE_STYLE = """
<style>
    * { box-sizing: border-box; }
    body {
        margin: 0; min-height: 100vh; display: grid; place-items: center;
        padding: 20px; font-family: Arial, sans-serif;
        background: linear-gradient(135deg, #dbeafe, #f5d0fe);
        color: #1f2937;
    }
    .card {
        width: 100%; max-width: 420px; background: white;
        padding: 32px; border-radius: 18px;
        box-shadow: 0 12px 35px rgba(0,0,0,.12);
    }
    h1 { margin-top: 0; text-align: center; color: #4338ca; }
    p { line-height: 1.5; }
    label { display: block; margin: 16px 0 7px; font-weight: bold; }
    input {
        width: 100%; padding: 12px; border: 1px solid #cbd5e1;
        border-radius: 8px; font-size: 16px;
    }
    button {
        width: 100%; margin-top: 20px; padding: 13px;
        border: 0; border-radius: 8px; background: #4f46e5;
        color: white; font-size: 16px; font-weight: bold; cursor: pointer;
    }
    button:hover { background: #3730a3; }
    .note { background: #eef2ff; padding: 12px; border-radius: 8px; font-size: 14px; }
    .error { color: #b91c1c; background: #fee2e2; padding: 10px; border-radius: 8px; }
    .success { text-align: center; }
    .success h1 { color: #15803d; }
    .logout { background: #64748b; }
    .logout:hover { background: #475569; }
    ul { padding-left: 20px; }
</style>
"""

def page(content, title="Sakshi Login"):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    {PAGE_STYLE}
</head>
<body>
    {content}
</body>
</html>"""

def login_page(error=""):
    error_html = f'<p class="error">{html.escape(error)}</p>' if error else ""
    content = f"""
    <main class="card">
        <h1>Login Page</h1>
        <p style="text-align:center">Welcome! Please enter your details.</p>
        {error_html}
        <form method="POST" action="/login">
            <label for="username">Username</label>
            <input id="username" name="username" type="text"
                   placeholder="Enter your username" required>

            <label for="password">Password</label>
            <input id="password" name="password" type="password"
                   placeholder="Enter your password" required
                   pattern="(?=.*[a-z])(?=.*[A-Z])(?=.*[^A-Za-z0-9]).{8,}"
                   title="Use at least 8 characters, including an uppercase letter, a lowercase letter and a special character.">

            <div class="note">
                <strong>Password requirements:</strong>
                <ul>
                    <li>At least 8 characters</li>
                    <li>At least one uppercase letter (A–Z)</li>
                    <li>At least one lowercase letter (a–z)</li>
                    <li>At least one special character (for example: @, #, !)</li>
                </ul>
            </div>
            <button type="submit">Login</button>
        </form>
    </main>
    """
    return page(content)

def home_page():
    content = """
    <main class="card success">
        <h1>Login Successful!</h1>
        <h2>Welcome Sakshi!</h2>
        <p>You have successfully login into the website.</p>
        <form method="POST" action="/logout">
            <button class="logout" type="submit">Logout</button>
        </form>
    </main>
    """
    return page(content, "Home - Sakshi")

class LoginHandler(BaseHTTPRequestHandler):
    def send_html(self, body, status=200, cookie_header=None):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        if cookie_header:
            self.send_header("Set-Cookie", cookie_header)
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def get_session(self):
        cookies = SimpleCookie(self.headers.get("Cookie", ""))
        if "session" not in cookies:
            return None
        return cookies["session"].value

    def do_GET(self):
        if self.path == "/":
            session_id = self.get_session()
            if session_id in ACTIVE_SESSIONS:
                self.send_html(home_page())
            else:
                self.send_html(login_page())
        else:
            self.send_error(404, "Page not found")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        form_data = parse_qs(self.rfile.read(length).decode("utf-8"))

        if self.path == "/login":
            username = form_data.get("username", [""])[0].strip()
            password = form_data.get("password", [""])[0]

            if not username or not password:
                self.send_html(login_page("Please fill in both the username and password."), 400)
                return

            has_upper = any(char.isupper() for char in password)
            has_lower = any(char.islower() for char in password)
            has_special = any(not char.isalnum() for char in password)

            if len(password) < 8 or not has_upper or not has_lower or not has_special:
                self.send_html(
                    login_page("Password must be at least 8 characters and include uppercase, lowercase and a special character."),
                    400
                )
                return

            session_id = secrets.token_urlsafe(24)
            ACTIVE_SESSIONS.add(session_id)
            self.send_response(303)
            self.send_header("Location", "/")
            self.send_header("Set-Cookie", f"session={session_id}; HttpOnly; SameSite=Lax; Path=/")
            self.end_headers()

        elif self.path == "/logout":
            session_id = self.get_session()
            if session_id in ACTIVE_SESSIONS:
                ACTIVE_SESSIONS.remove(session_id)
            self.send_response(303)
            self.send_header("Location", "/")
            self.send_header("Set-Cookie", "session=; Max-Age=0; HttpOnly; SameSite=Lax; Path=/")
            self.end_headers()
        else:
            self.send_error(404, "Page not found")

    def log_message(self, format, *args):
        # Keep the terminal output simple for beginners.
        print("%s - %s" % (self.address_string(), format % args))

if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), LoginHandler)
    print(f"\nWebsite is running! Open this address in your browser:\nhttp://{HOST}:{PORT}")
    print("To stop the website, return to this window and press Ctrl + C.\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nWebsite stopped.")
        server.server_close()

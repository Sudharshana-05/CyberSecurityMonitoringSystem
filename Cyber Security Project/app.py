

 
 
# ---------------- API: PORT SCAN ---------------- #
from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
from monitor import get_system_data
from detector import detect_abnormal
from whitelist import generate_whitelist
from alerts import send_alert
from werkzeug.security import generate_password_hash, check_password_hash
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from itsdangerous import URLSafeTimedSerializer
import psutil
 
# Email config (GMAIL)
 
app = Flask(__name__)
CORS(app)
 
# Secret key for token
app.config['SECRET_KEY'] = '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'
serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])
 
# ---------------- DATABASE CONFIG ---------------- #
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Aswathach%4006@localhost:5433/SYSTEM_MONITOR'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
 
 
db = SQLAlchemy(app)
 
# ---------------- MODELS ---------------- #
 
class SystemMetrics(db.Model):
    __tablename__ = "system_metrics"
 
    id = db.Column(db.Integer, primary_key=True)
    cpu = db.Column(db.Float, nullable=False)
    memory = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
 
 
class AlertLog(db.Model):
    __tablename__ = "alert_logs"
 
    id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
 
 
class User(db.Model):
    __tablename__ = "users"
 
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
 
 
# ---------------- PAGE ROUTES ---------------- #
 
@app.route("/")
def login_page():
    return render_template("login.html")
 
@app.route('/login-success')
def login_success():
    return render_template('success.html')
 
@app.route('/access-denied')
def access_denied():
    return render_template('access_denied.html')
 
@app.route('/user-not-found')
def user_not_found():
    return render_template('user_not_found.html')
 
 
@app.route("/signup")
def signup_page():
    return render_template("signup.html")
 
@app.route('/signup-success')
def signup_success():
    return render_template('signup_success.html')
 
@app.route("/forgot")
def forgot_page():
    return render_template("forgot.html")
 
 
@app.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")
 
 
@app.route('/reset-password/<token>')
def reset_password_page(token):
    return render_template("reset.html", token=token)
 
# ---------------- AUTH APIs ---------------- #
 
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
 
    email = data.get('email')
    password = data.get('password')
 
    if not email or not password:
        return jsonify({"message": "Missing fields"}), 400
 
    # Check if user exists
    if User.query.filter_by(email=email).first():
        return jsonify({"message": "User already exists"}), 400
 
    # Hash password
    hashed_password = generate_password_hash(password)
 
    # Save user
    new_user = User(email=email, password=hashed_password)
    db.session.add(new_user)
    db.session.commit()
 
    return jsonify({"message": "User registered successfully"})
 
# LOGIN
@app.route('/login', methods=['POST'])
def login_api():
    data = request.get_json()
 
    email = data.get('email')
    password = data.get('password')
 
    user = User.query.filter_by(email=email).first()
 
    if not user:
        return jsonify({"status": "error", "message": "User not found"}), 404
 
    if check_password_hash(user.password, password):
        return jsonify({"status": "success", "message": "Login successful"})
    else:
        return jsonify({"status": "error", "message": "Invalid credentials"}), 401
   
@app.route('/check-user', methods=['POST'])
def check_user():
    data = request.get_json()
    email = data.get('email')
 
    user = User.query.filter_by(email=email).first()
 
    if user:
        return jsonify({"message": "User exists"}), 200
    else:
        return jsonify({"message": "User not found"}), 404
   
app.config['SECRET_KEY'] = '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'
serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])

from flask import Flask, request, jsonify
from itsdangerous import URLSafeTimedSerializer
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import os

app = Flask(__name__)

# Secret key
app.config['SECRET_KEY'] = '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'

# Token generator
serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])

@app.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    email = data.get('email')

    # Generate token
    token = serializer.dumps(email, salt='password-reset')

    reset_link = f"https://your-railway-app.up.railway.app/reset-password/{token}"

    # Send email
    message = Mail(
        from_email='sudharshana2k2@gmail.com',
        to_emails=email,
        subject='Password Reset Request',
        html_content=f'''
            <h3>Reset Your Password</h3>
            <p>Click below link:</p>
            <a href="{reset_link}">{reset_link}</a>
        '''
    )

    try:
        sg = SendGridAPIClient(os.environ.get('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'))
        sg.send(message)
        return jsonify({"message": "Reset link sent!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
 
 
 
 
 
#Reset Password
@app.route('/reset-password/<token>', methods=['GET'])
def reset_page(token):
    try:
        email = serializer.loads(token, salt='password-reset', max_age=3600)
        return f"Reset page for {email}"
    except:
        return "Invalid or expired token"
# @app.route('/reset-password/<token>', methods=['POST'])
# def reset_password(token):
#     try:
#         email = serializer.loads(token, salt='password-reset', max_age=600)
#     except:
#         return jsonify({"message": "Invalid or expired link"}), 400
 
#     data = request.get_json()
#     new_password = data.get('password')
 
#     if not new_password:
#         return jsonify({"message": "Password required"}), 400
 
#     user = User.query.filter_by(email=email).first()
 
#     if not user:
#         return jsonify({"message": "User not found"}), 404
 
#     user.password = generate_password_hash(new_password)
#     db.session.commit()
 
#     return jsonify({"message": "Password updated successfully"})
# # ---------------- API: LIVE DATA ---------------- #
 
@app.route("/api/data")
def api_data():
    try:
        system_data = get_system_data()
 
        known_processes = generate_whitelist()
 
        cpu = system_data.get("cpu", 0)
        memory = system_data.get("memory", 0)
 
        alerts = detect_abnormal(system_data, known_processes)
 
        # Save metrics
        metric = SystemMetrics(cpu=cpu, memory=memory)
        db.session.add(metric)
 
        # Limit DB size
        if SystemMetrics.query.count() > 1000:
            old = SystemMetrics.query.order_by(SystemMetrics.timestamp.asc()).first()
            if old:
                db.session.delete(old)
 
        # Save alerts
        for alert in alerts:
            db.session.add(AlertLog(message=alert))
            send_alert(alert)
 
        db.session.commit()
        recent_alerts = AlertLog.query.order_by(AlertLog.timestamp.desc()).limit(15).all()
        return jsonify({
           "system_data": system_data,
           "alerts": [
                 f"{a.message} ({a.timestamp.strftime('%H:%M:%S')})"
                 for a in recent_alerts
                 ]
           })
 
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
 
 
# ---------------- API: HISTORY ---------------- #
 
@app.route("/api/history")
def get_history():
    records = SystemMetrics.query.order_by(SystemMetrics.timestamp.desc()).limit(20).all()
 
    return jsonify([
        {
            "cpu": r.cpu,
            "memory": r.memory,
            "time": r.timestamp.strftime("%H:%M:%S")
        }
        for r in reversed(records)
    ])
 
 
# ---------------- API: PORT SCAN ---------------- #
 
@app.route("/api/scan")
def scan_ports_api():
    from scanner import scan_ports
    ports = scan_ports()
    return jsonify({"open_ports": ports})
 
# NETWORK CONNECTIONS API
# -------------------------------
@app.route('/api/connections')
def get_connections():
    connections = []
 
    for conn in psutil.net_connections(kind='inet'):
        try:
            laddr = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "-"
            raddr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "-"
 
            pid = conn.pid
            process_name = "Unknown"
 
            if pid:
                try:
                    process_name = psutil.Process(pid).name()
                except:
                    process_name = "Access Denied"
 
            connections.append({
                "local_address": laddr,
                "remote_address": raddr,
                "status": conn.status,
                "pid": pid,
                "process": process_name
            })
 
        except:
            continue
 
    return jsonify(connections)
 
 
 
@app.route('/network-usage')
def network_usage():
    net = psutil.net_io_counters()
    return jsonify({
        "sent": net.bytes_sent,
        "recv": net.bytes_recv
    })
 
 
# ---------------- MAIN ---------------- #
 
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
   
 
    app.run(debug=True)
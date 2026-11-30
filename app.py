from flask import Flask, request, jsonify, render_template_string
import requests
import socket
import ssl
from urllib.parse import urlparse
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SpectraGuard | Executive Threat & Security Audit</title>
    <style>
        :root { --bg: #050811; --card: rgba(15, 23, 42, 0.88); --gold: #f59e0b; --gold-light: #fde68a; --emerald: #10b981; --red: #ef4444; --blue: #38bdf8; --text: #f8fafc; --muted: #94a3b8; }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Segoe UI', system-ui, sans-serif; background-color: var(--bg); background-image: radial-gradient(circle at 12% 12%, rgba(245, 158, 11, 0.15), transparent 38%), radial-gradient(circle at 88% 88%, rgba(16, 185, 129, 0.15), transparent 38%); color: var(--text); min-height: 100vh; padding-bottom: 60px; }
        .navbar { display: flex; justify-content: space-between; align-items: center; padding: 18px 8%; background: rgba(5, 8, 17, 0.94); border-bottom: 1px solid rgba(245, 158, 11, 0.25); position: sticky; top: 0; z-index: 100; }
        .brand { display: flex; align-items: center; gap: 14px; }
        .logo-badge { width: 42px; height: 42px; border-radius: 10px; background: linear-gradient(135deg, #f59e0b, #10b981); display: flex; align-items: center; justify-content: center; font-weight: 900; color: #050811; font-size: 1.15rem; box-shadow: 0 0 20px rgba(245, 158, 11, 0.35); }
        .brand-title { font-weight: 800; font-size: 1.25rem; letter-spacing: 1.5px; background: linear-gradient(90deg, #fde68a, #ffffff, #6ee7b7); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
        .brand-sub { font-size: 0.72rem; color: var(--muted); letter-spacing: 1.5px; text-transform: uppercase; }
        .btn-outline { background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(245, 158, 11, 0.4); color: var(--gold-light); padding: 9px 18px; border-radius: 8px; font-weight: 600; cursor: pointer; transition: 0.2s; }
        .btn-outline:hover { background: var(--gold); color: #050811; }
        .container { max-width: 1100px; margin: 0 auto; padding: 45px 20px 0; }
        .hero { text-align: center; margin-bottom: 35px; }
        .pill { display: inline-block; padding: 6px 16px; border-radius: 50px; background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.3); color: var(--gold-light); font-size: 0.78rem; font-weight: 600; margin-bottom: 16px; }
        .hero h1 { font-size: 2.6rem; font-weight: 800; margin-bottom: 12px; letter-spacing: -0.5px; }
        .hero h1 span { color: var(--emerald); }
        .hero p { color: var(--muted); max-width: 640px; margin: 0 auto; font-size: 1rem; line-height: 1.6; }
        .search-box { display: flex; gap: 12px; max-width: 760px; margin: 30px auto; background: var(--card); padding: 12px; border-radius: 16px; border: 1px solid rgba(245, 158, 11, 0.35); box-shadow: 0 15px 40px rgba(0, 0, 0, 0.6), 0 0 25px rgba(245, 158, 11, 0.12); }
        .search-box input { flex: 1; background: #020617; border: 1px solid rgba(255, 255, 255, 0.12); color: #fff; padding: 14px 18px; border-radius: 10px; font-size: 1rem; font-family: Consolas, monospace; outline: none; }
        .search-box input:focus { border-color: var(--emerald); }
        .btn-run { background: linear-gradient(135deg, #10b981, #059669); color: #050811; font-weight: 800; border: none; padding: 0 28px; border-radius: 10px; cursor: pointer; font-size: 0.95rem; transition: 0.2s; box-shadow: 0 4px 20px rgba(16, 185, 129, 0.35); }
        .btn-run:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(16, 185, 129, 0.55); }
        .hidden { display: none !important; }
        .loader { text-align: center; padding: 40px 0; }
        .spinner { width: 48px; height: 48px; border: 4px solid rgba(16, 185, 129, 0.2); border-top-color: var(--emerald); border-radius: 50%; animation: spin 0.9s linear infinite; margin: 0 auto 14px; }
        @keyframes spin { to { transform: rotate(360deg); } }
        .error-box { max-width: 760px; margin: 15px auto; padding: 14px 20px; background: rgba(239, 68, 68, 0.15); border: 1px solid var(--red); color: #fca5a5; border-radius: 10px; text-align: center; }
        .grid-top { display: grid; grid-template-columns: 1fr 2fr; gap: 22px; margin-top: 25px; }
        .grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; }
        @media (max-width: 768px) { .grid-top { grid-template-columns: 1fr; } .search-box { flex-direction: column; } .btn-run { padding: 14px; } }
        .card { background: var(--card); border: 1px solid rgba(255, 255, 255, 0.09); border-radius: 16px; padding: 24px; box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45); }
        .score-card { display: flex; justify-content: space-between; align-items: center; }
        .card-label { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 1.2px; color: var(--muted); margin-bottom: 8px; }
        .score-num { font-size: 3.2rem; font-weight: 800; color: var(--emerald); line-height: 1; }
        .grade-circle { width: 76px; height: 76px; border-radius: 50%; border: 3px solid rgba(245, 158, 11, 0.45); background: rgba(245, 158, 11, 0.08); display: flex; align-items: center; justify-content: center; font-size: 2rem; font-weight: 800; color: var(--gold-light); }
        .meta-header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid rgba(255, 255, 255, 0.08); padding-bottom: 12px; margin-bottom: 16px; }
        .ssl-pill { padding: 4px 12px; border-radius: 50px; font-size: 0.75rem; font-weight: 700; background: rgba(16, 185, 129, 0.15); color: #6ee7b7; border: 1px solid rgba(16, 185, 129, 0.35); }
        .meta-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
        .meta-item span { display: block; }
        .meta-k { font-size: 0.75rem; color: var(--muted); margin-bottom: 4px; }
        .meta-v { font-family: Consolas, monospace; font-size: 0.95rem; font-weight: 700; color: #fff; word-break: break-all; }
        .sec-head { display: flex; justify-content: space-between; align-items: center; margin: 38px 0 16px; }
        .sec-title { font-size: 0.9rem; text-transform: uppercase; letter-spacing: 1.8px; color: var(--gold-light); font-weight: 700; }
        .count-pill { background: rgba(255,255,255,0.08); padding: 5px 14px; border-radius: 50px; font-size: 0.8rem; }
        .matrix-card { background: var(--card); border-radius: 14px; padding: 20px; border: 1px solid rgba(255, 255, 255, 0.08); }
        .matrix-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
        .badge-safe { background: rgba(16, 185, 129, 0.15); color: #6ee7b7; padding: 3px 10px; border-radius: 6px; font-size: 0.72rem; font-weight: 800; }
        .badge-vuln { background: rgba(239, 68, 68, 0.18); color: #fca5a5; padding: 3px 10px; border-radius: 6px; font-size: 0.72rem; font-weight: 800; }
        .issue-card { background: var(--card); border: 1px solid rgba(255, 255, 255, 0.08); border-left: 5px solid var(--red); border-radius: 14px; padding: 22px 26px; margin-bottom: 16px; }
        .issue-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; flex-wrap: wrap; gap: 8px; }
        .layer-tag { font-family: Consolas, monospace; color: var(--blue); font-size: 0.85rem; font-weight: 700; }
        .risk-tag { background: rgba(239, 68, 68, 0.18); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.35); padding: 3px 10px; border-radius: 6px; font-size: 0.72rem; font-weight: 800; }
        .issue-title { font-size: 1.15rem; font-weight: 700; color: #fff; margin-bottom: 6px; }
        .issue-attack { color: #fda4af; font-size: 0.92rem; margin-bottom: 12px; }
        .fix-box { background: #020617; border: 1px solid rgba(16, 185, 129, 0.3); padding: 12px 16px; border-radius: 10px; font-family: Consolas, monospace; font-size: 0.86rem; color: #6ee7b7; }
        .fix-label { display: block; font-size: 0.7rem; text-transform: uppercase; color: var(--muted); margin-bottom: 4px; font-family: 'Segoe UI', sans-serif; }
    </style>
</head>
<body>
    <nav class="navbar">
        <div class="brand"><div class="logo-badge">SG</div><div><div class="brand-title">SPECTRAGUARD</div><div class="brand-sub">Executive Security Intelligence</div></div></div>
        <button onclick="window.print()" id="printBtn" class="btn-outline hidden">Export Executive Report</button>
    </nav>
    <main class="container">
        <div class="hero">
            <div class="pill">Next-Gen Defensive Posture &amp; Vulnerability Advisor</div>
            <h1>Audit Your Website's <span>Attack Surface</span></h1>
            <p>Discover where your website is weak, understand why attackers can exploit it across OSI Layers 3-7, and get instant remediation code.</p>
            <form id="scanForm" class="search-box">
                <input type="text" id="urlInput" placeholder="Enter website domain (e.g., example.com)" required>
                <button type="submit" class="btn-run">Run Deep Audit</button>
            </form>
            <div id="errorMsg" class="error-box hidden"></div>
        </div>
        <div id="loader" class="loader hidden">
            <div class="spinner"></div>
            <p style="color: #6ee7b7; font-weight: 600;">Analyzing OSI Layers 3-7, Ports, DNS &amp; SSL Posture...</p>
            <p style="color: #64748b; font-size: 0.82rem; margin-top: 4px;">Running passive non-intrusive diagnostics</p>
        </div>
        <div id="resultsSection" class="hidden">
            <div class="grid-top">
                <div class="card score-card">
                    <div><div class="card-label">Security Health Score</div><div><span id="scoreVal" class="score-num">85</span> <span style="color: var(--muted);">/ 100</span></div><div style="font-size: 0.8rem; color: var(--muted); margin-top: 8px;">Enterprise Posture Analysis</div></div>
                    <div class="grade-circle" id="gradeBadge">A</div>
                </div>
                <div class="card">
                    <div class="meta-header"><span class="card-label" style="margin:0;">Target Infrastructure Profile</span><span id="sslBadge" class="ssl-pill">SSL Active</span></div>
                    <div class="meta-grid">
                        <div class="meta-item"><span class="meta-k">Target Domain</span><span id="targetDomain" class="meta-v">-</span></div>
                        <div class="meta-item"><span class="meta-k">Resolved IP</span><span id="targetIp" class="meta-v" style="color: var(--gold-light);">-</span></div>
                        <div class="meta-item"><span class="meta-k">Server Signature</span><span id="targetServer" class="meta-v">-</span></div>
                    </div>
                </div>
            </div>
            <div class="sec-head"><span class="sec-title">Attack Susceptibility Matrix (OSI Layers)</span></div>
            <div class="grid-3" id="threatMatrix"></div>
            <div class="sec-head"><span class="sec-title">Detected Weaknesses &amp; How to Remove Them</span><span id="issueCount" class="count-pill">0 Issues Found</span></div>
            <div id="weaknessList"></div>
        </div>
    </main>
    <script>
        const form = document.getElementById('scanForm'), loader = document.getElementById('loader'), resultsSection = document.getElementById('resultsSection'), errorMsg = document.getElementById('errorMsg'), printBtn = document.getElementById('printBtn');
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const url = document.getElementById('urlInput').value.trim();
            if (!url) return;
            errorMsg.classList.add('hidden'); resultsSection.classList.add('hidden'); printBtn.classList.add('hidden'); loader.classList.remove('hidden');
            try {
                const res = await fetch('/scan', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url }) });
                const data = await res.json();
                loader.classList.add('hidden');
                if (!res.ok || data.error) { errorMsg.textContent = data.error || 'Error scanning target domain.'; errorMsg.classList.remove('hidden'); return; }
                renderDashboard(data);
            } catch (err) {
                loader.classList.add('hidden'); errorMsg.textContent = 'Server connection error. Make sure app.py is running.'; errorMsg.classList.remove('hidden');
            }
        });
        function renderDashboard(data) {
            resultsSection.classList.remove('hidden'); printBtn.classList.remove('hidden');
            document.getElementById('scoreVal').textContent = data.score;
            document.getElementById('gradeBadge').textContent = data.grade;
            document.getElementById('targetDomain').textContent = data.domain;
            document.getElementById('targetIp').textContent = data.ip_address;
            document.getElementById('targetServer').textContent = data.server;
            const sslBadge = document.getElementById('sslBadge');
            sslBadge.textContent = data.ssl_status;
            if (data.ssl_status.includes('Inactive')) { sslBadge.style.background = 'rgba(239, 68, 68, 0.15)'; sslBadge.style.color = '#fca5a5'; sslBadge.style.borderColor = 'rgba(239, 68, 68, 0.35)'; }
            else { sslBadge.style.background = 'rgba(16, 185, 129, 0.15)'; sslBadge.style.color = '#6ee7b7'; sslBadge.style.borderColor = 'rgba(16, 185, 129, 0.35)'; }
            const hasCsp = !data.issues.some(i => i.weakness.includes('Content-Security-Policy'));
            const hasHsts = !data.issues.some(i => i.weakness.includes('HSTS'));
            const hasSpf = !data.issues.some(i => i.weakness.includes('SPF'));
            const matrixData = [
                { title: 'Layer 3: DNS & Email Spoofing', status: hasSpf ? 'PROTECTED' : 'VULNERABLE', safe: hasSpf, desc: hasSpf ? 'SPF record prevents domain phishing spoofing.' : 'Missing SPF allows attackers to spoof domain emails.' },
                { title: 'Layer 5-6: MITM & SSL Strip', status: hasHsts ? 'HARDENED' : 'EXPOSED', safe: hasHsts, desc: hasHsts ? 'HSTS & TLS enforce encrypted transport.' : 'Missing HSTS allows protocol downgrade attacks.' },
                { title: 'Layer 7: XSS & Script Injection', status: hasCsp ? 'PROTECTED' : 'AT RISK', safe: hasCsp, desc: hasCsp ? 'CSP header restricts malicious scripts.' : 'Missing CSP allows Cross-Site Scripting (XSS).' }
            ];
            document.getElementById('threatMatrix').innerHTML = matrixData.map(m => `<div class="matrix-card" style="border-color: ${m.safe ? 'rgba(16, 185, 129, 0.25)' : 'rgba(239, 68, 68, 0.35)'};"><div class="matrix-top"><span style="font-size:0.85rem; font-weight:700;">${m.title}</span><span class="${m.safe ? 'badge-safe' : 'badge-vuln'}">${m.status}</span></div><p style="font-size:0.82rem; color: var(--muted); line-height: 1.5;">${m.desc}</p></div>`).join('');
            document.getElementById('issueCount').textContent = `${data.issues.length} Issues Found`;
            const listEl = document.getElementById('weaknessList');
            if (data.issues.length === 0) { listEl.innerHTML = `<div class="issue-card" style="border-left-color: #10b981; text-align: center;"><div class="issue-title" style="color: #6ee7b7;">Enterprise Grade Security Confirmed</div><p style="color: var(--muted); font-size: 0.9rem;">All critical OSI Layer 3-7 security headers, DNS records, and TLS configurations are active.</p></div>`; }
            else { listEl.innerHTML = data.issues.map(issue => `<div class="issue-card" style="border-left-color: ${issue.severity === 'HIGH' ? '#ef4444' : issue.severity === 'MEDIUM' ? '#f97316' : '#eab308'};"><div class="issue-top"><span class="layer-tag">${issue.layer}</span><span class="risk-tag">${issue.severity} RISK</span></div><div class="issue-title">${issue.weakness}</div><div class="issue-attack"><strong>Potential Attack:</strong> ${issue.attack}</div><div class="fix-box"><span class="fix-label">Recommended Remediation</span>${issue.fix}</div></div>`).join(''); }
        }
    </script>
</body>
</html>"""

def analyze_website(raw_url):
    raw_url = raw_url.strip()
    if not raw_url.startswith(('http://', 'https://')):
        raw_url = 'https://' + raw_url
    parsed = urlparse(raw_url)
    domain = parsed.netloc.split(':')[0]

    report = {"target": raw_url, "domain": domain, "score": 100, "grade": "A+", "ip_address": "Unknown", "ssl_status": "Inactive / Unverified", "server": "Hidden / Protected", "issues": []}

    # LAYER 3: NETWORK & DNS CHECKS
    try:
        report["ip_address"] = socket.gethostbyname(domain)
    except Exception:
        return {"error": f"Layer 3 Error: Domain '{domain}' resolve nahi ho saka. Sahi URL check karein."}

    try:
        dns_res = requests.get(f"https://dns.google{domain}&type=TXT", timeout=5).json()
        if "v=spf1" not in str(dns_res.get("Answer", "")).lower():
            report["score"] -= 10
            report["issues"].append({"layer": "Layer 3 (Network & DNS Layer)", "severity": "MEDIUM", "weakness": "Missing SPF (Sender Policy Framework) DNS Record", "attack": "Email Spoofing & Phishing Impersonation Attacks", "fix": "Add a TXT DNS record: v=spf1 include:_://yourdomain.com -all"})
    except Exception:
        pass

    # LAYER 4: TRANSPORT LAYER (RISKY PORTS)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1.5)
            if sock.connect_ex((domain, 21)) == 0:
                report["score"] -= 15
                report["issues"].append({"layer": "Layer 4 (Transport Layer - TCP)", "severity": "HIGH", "weakness": "Open Legacy Port 21 (Unencrypted FTP)", "attack": "Credential Sniffing & Brute-Force Attack", "fix": "Close Port 21 on firewall and migrate to encrypted SFTP (Port 22)."})
    except Exception:
        pass

    # LAYER 5-6: SESSION & PRESENTATION (TLS/SSL)
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(5)
            s.connect((domain, 443))
            tls_version = s.version()
            report["ssl_status"] = f"Active ({tls_version})"
            if tls_version in ["TLSv1", "TLSv1.1"]:
                report["score"] -= 20
                report["issues"].append({"layer": "Layer 5-6 (Session & Presentation)", "severity": "HIGH", "weakness": f"Outdated Encryption Protocol ({tls_version})", "attack": "POODLE / BEAST & Man-in-the-Middle (MITM) Decryption", "fix": "Disable TLS 1.0/1.1 and enforce TLS 1.2 or TLS 1.3 on your server."})
    except Exception:
        report["score"] -= 25
        report["issues"].append({"layer": "Layer 5-6 (Session & Presentation)", "severity": "HIGH", "weakness": "Invalid or Missing SSL/TLS Certificate", "attack": "Man-in-the-Middle (MITM) & Packet Sniffing", "fix": "Install a valid SSL/TLS certificate (e.g., Let's Encrypt) and enforce HTTPS."})

    # LAYER 7: APPLICATION LAYER (HEADERS & COOKIES)
    try:
        resp = requests.get(raw_url, timeout=8, verify=False, headers={"User-Agent": "SpectraGuard-Auditor/2.0"})
        headers = resp.headers

        if resp.url.startswith("http://"):
            report["score"] -= 15
            report["issues"].append({"layer": "Layer 4-7 (Transport / Application)", "severity": "HIGH", "weakness": "Website Accessible Over Unencrypted HTTP", "attack": "Session Hijacking & SSL Stripping Attack", "fix": "Configure a permanent 301 redirect from HTTP to HTTPS."})

        if "Server" in headers:
            report["server"] = headers["Server"]
            report["score"] -= 5
            report["issues"].append({"layer": "Layer 7 (Application Layer)", "severity": "LOW", "weakness": f"Server Banner Exposed ({headers['Server']})", "attack": "Version Fingerprinting & Targeted CVE Exploits", "fix": "Disable ServerTokens / hide the Server header in web server config."})

        if "X-Powered-By" in headers:
            report["score"] -= 10
            report["issues"].append({"layer": "Layer 7 (Application Layer)", "severity": "MEDIUM", "weakness": f"Technology Stack Exposed ({headers['X-Powered-By']})", "attack": "Framework-Specific Vulnerability Exploitation", "fix": "Remove 'X-Powered-By' header (e.g., app.disable('x-powered-by'))."})

        if "Strict-Transport-Security" not in headers:
            report["score"] -= 10
            report["issues"].append({"layer": "Layer 5-6 (Transport Security)", "severity": "MEDIUM", "weakness": "Missing HSTS (Strict-Transport-Security) Header", "attack": "SSL Stripping & Protocol Downgrade Attacks", "fix": "Add: Strict-Transport-Security: max-age=31536000; includeSubDomains"})

        if "Content-Security-Policy" not in headers:
            report["score"] -= 15
            report["issues"].append({"layer": "Layer 7 (Application Layer)", "severity": "HIGH", "weakness": "Missing Content-Security-Policy (CSP)", "attack": "Cross-Site Scripting (XSS) & Malicious Script Injection", "fix": "Add: Content-Security-Policy: default-src 'self';"})

        if "X-Frame-Options" not in headers:
            report["score"] -= 10
            report["issues"].append({"layer": "Layer 7 (Application Layer)", "severity": "MEDIUM", "weakness": "Missing X-Frame-Options Header", "attack": "Clickjacking / UI Redressing Attacks", "fix": "Add: X-Frame-Options: DENY"})

        if "X-Content-Type-Options" not in headers:
            report["score"] -= 5
            report["issues"].append({"layer": "Layer 7 (Application Layer)", "severity": "LOW", "weakness": "Missing X-Content-Type-Options Header", "attack": "MIME-Type Sniffing & Drive-By Download Attacks", "fix": "Add: X-Content-Type-Options: nosniff"})

        if "Referrer-Policy" not in headers:
            report["score"] -= 5
            report["issues"].append({"layer": "Layer 7 (Application Layer)", "severity": "LOW", "weakness": "Missing Referrer-Policy Header", "attack": "Sensitive URL Token & Session Data Leakage", "fix": "Add: Referrer-Policy: strict-origin-when-cross-origin"})

        raw_cookies = headers.get("Set-Cookie", "")
        if raw_cookies and ("httponly" not in raw_cookies.lower() or "secure" not in raw_cookies.lower()):
            report["score"] -= 10
            report["issues"].append({"layer": "Layer 7 (Application - Session Cookies)", "severity": "MEDIUM", "weakness": "Insecure Session Cookies (Missing HttpOnly or Secure Flag)", "attack": "Cookie Theft via XSS & Session Hijacking", "fix": "Set 'HttpOnly; Secure; SameSite=Strict' flags on all session cookies."})

    except Exception as e:
        return {"error": f"Website se rabta nahi ho saka: {str(e)}"}

    report["score"] = max(0, report["score"])
    if report["score"] >= 90: report["grade"] = "A+"
    elif report["score"] >= 80: report["grade"] = "A"
    elif report["score"] >= 65: report["grade"] = "B"
    elif report["score"] >= 50: report["grade"] = "C"
    else: report["grade"] = "F"

    return report

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/scan", methods=["POST"])
def scan():
    data = request.get_json()
    url = data.get("url", "") if data else ""
    if not url:
        return jsonify({"error": "Please enter a valid website URL."}), 400
    result = analyze_website(url)
    if "error" in result:
        return jsonify(result), 400
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=False, port=8080)

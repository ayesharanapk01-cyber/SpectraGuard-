# 🛡️ SpectraGuard — Executive OSI Layer & Web Security Auditor

**SpectraGuard** is a passive, non-intrusive web security auditing tool built with **Python (Flask)** that analyzes a website's public attack surface across **OSI Layers 3–7**, identifies potential attack vectors, and generates instant remediation code.

## ✨ Key Features
- **OSI Layer 3–7 Diagnostics:** Inspects DNS/SPF email spoofing protection (Layer 3), legacy TCP port exposure (Layer 4), TLS/SSL protocol strength (Layer 5–6), and HTTP security headers & session cookies (Layer 7).
- **Attack Susceptibility Matrix:** Maps missing defenses directly to real-world cyber threats (XSS, MITM/SSL Stripping, Clickjacking, Phishing Spoofing, and Session Hijacking).
- **Automated Risk Scoring (A+ to F):** Calculates an executive security posture score out of 100.
- **Instant Remediation Code:** Provides copy-pasteable configuration fixes for every detected weakness.
- **Executive PDF Export:** Built-in print-ready report export for security audits.

## 🚀 How to Run Locally
1. Install dependencies:
   ```bash
   pip install flask requests urllib3
   ```
2. Run the application:
   ```bash
   python app.py
   ```📊 **[View Executive Project Presentation (PDF)](./SpectraGuard_Presentation.pdf)**

3. Open `http://127.0.0.1:8080` in your browser and enter any website domain to audit.

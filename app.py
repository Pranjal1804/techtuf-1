from flask import Flask, request, render_template_string, session
import sqlite3
import os
import re

app = Flask(__name__)
app.secret_key = os.urandom(24)
def init_db():
    conn = sqlite3.connect('ctf.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS flags 
                 (id INTEGER PRIMARY KEY, flag_data TEXT, description TEXT)''')
    c.execute("DELETE FROM users")
    c.execute("DELETE FROM flags")
    
    c.execute("INSERT INTO users VALUES (1, 'admin', 'sup3r_s3cr3t_p@ssw0rd!', 'administrator')")
    c.execute("INSERT INTO users VALUES (2, 'guest', 'guest123', 'user')")
    c.execute("INSERT INTO users VALUES (3, 'john_doe', 'password', 'user')")
    
    c.execute("INSERT INTO flags VALUES (1, 'FOS{SQL_1nj3ct10n_M@st3r_0f_Qu3r13s}', 'Main flag')")
    
    conn.commit()
    conn.close()

def basic_waf(query):
    blocked_patterns = [
        r'\bor\b.*\b1\b.*=.*\b1\b',  
        r'\bunion\b.*\bselect\b',     
        r'--\s',                       
        r'#',                          
        r'/\*.*\*/',                   
        r'\bdrop\b',                   
        r'\bdelete\b',                 
        r'\bupdate\b',                 
        r';.*select',                  
    ]
    
    query_lower = query.lower()
    for pattern in blocked_patterns:
        if re.search(pattern, query_lower, re.IGNORECASE):
            return False
    return True

@app.route('/')
def index():
    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>SecureBank Login - CTF Challenge</title>
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
            }
            .container {
                background: white;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                max-width: 400px;
                width: 100%;
            }
            h1 {
                color: #667eea;
                text-align: center;
                margin-bottom: 10px;
            }
            .subtitle {
                text-align: center;
                color: #666;
                margin-bottom: 30px;
                font-size: 14px;
            }
            .form-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 5px;
                color: #333;
                font-weight: 500;
            }
            input {
                width: 100%;
                padding: 12px;
                border: 2px solid #e0e0e0;
                border-radius: 5px;
                font-size: 14px;
                box-sizing: border-box;
                transition: border-color 0.3s;
            }
            input:focus {
                outline: none;
                border-color: #667eea;
            }
            button {
                width: 100%;
                padding: 12px;
                background: #667eea;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: background 0.3s;
            }
            button:hover {
                background: #5568d3;
            }
            .error {
                background: #fee;
                border: 1px solid #fcc;
                color: #c33;
                padding: 10px;
                border-radius: 5px;
                margin-bottom: 20px;
            }
            .hint {
                background: #f0f0f0;
                padding: 15px;
                border-radius: 5px;
                margin-top: 20px;
                font-size: 13px;
                color: #555;
            }
            .hint-title {
                font-weight: 600;
                color: #667eea;
                margin-bottom: 5px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>SecureBank</h1>
            <div class="subtitle">The most "secure" banking system</div>
            
            {% if error %}
            <div class="error">{{ error }}</div>
            {% endif %}
            
            <form method="POST" action="/login">
                <div class="form-group">
                    <label>Username:</label>
                    <input type="text" name="username" required>
                </div>
                <div class="form-group">
                    <label>Password:</label>
                    <input type="password" name="password" required>
                </div>
                <button type="submit">Login</button>
            </form>
            
            <div class="hint">
                <div class="hint-title"> CTF Challenge Description:</div>
                "Our security team assures us that our new Web Application Firewall makes SQL injection 
                impossible. They said something about 'filtered patterns' and 'modern security'. 
                Can you prove them wrong? The administrator account holds the treasure you seek..."
                <br><br>
                <strong>Difficulty:</strong> Intermediate/Hard<br>
                <strong>Flag Format:</strong> FOS{...}
            </div>
        </div>
    </body>
    </html>
    '''
    error = session.pop('error', None)
    return render_template_string(html, error=error)

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username', '')
    password = request.form.get('password', '')
    
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"

    if not basic_waf(query):
        session['error'] = ' WAF Alert: Malicious pattern detected! Nice try, hacker.'
        return index()
    
    try:
        conn = sqlite3.connect('ctf.db')
        c = conn.cursor()
        result = c.execute(query).fetchone()
        conn.close()
        
        if result:
            if result[3] == 'administrator':
                conn = sqlite3.connect('ctf.db')
                c = conn.cursor()
                flag = c.execute("SELECT flag_data FROM flags WHERE id=1").fetchone()
                conn.close()
                
                success_html = f'''
                <!DOCTYPE html>
                <html>
                <head>
                    <title>Access Granted!</title>
                    <style>
                        body {{
                            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
                            display: flex;
                            justify-content: center;
                            align-items: center;
                            min-height: 100vh;
                            margin: 0;
                        }}
                        .container {{
                            background: white;
                            padding: 40px;
                            border-radius: 10px;
                            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                            text-align: center;
                            max-width: 500px;
                        }}
                        h1 {{ color: #11998e; margin-bottom: 20px; }}
                        .flag {{
                            background: #f0f0f0;
                            padding: 20px;
                            border-radius: 5px;
                            font-family: monospace;
                            font-size: 18px;
                            color: #c33;
                            font-weight: bold;
                            margin: 20px 0;
                            border: 2px dashed #11998e;
                        }}
                        .congrats {{ color: #555; margin-top: 20px; }}
                    </style>
                </head>
                <body>
                    <div class="container">
                        <h1> Congratulations!</h1>
                        <p>You've successfully bypassed the WAF and logged in as administrator!</p>
                        <div class="flag">{flag[0]}</div>
                        <div class="congrats">
                            Excellent work! You've demonstrated advanced SQL injection techniques.
                            <br>Remember: Always sanitize user inputs in production!
                        </div>
                    </div>
                </body>
                </html>
                '''
                return success_html
            else:
                session['error'] = 'Login successful, but you need administrator privileges to view the flag.'
                return index()
        else:
            session['error'] = 'Invalid credentials. Please try again.'
            return index()
            
    except Exception as e:
        session['error'] = f'Database error: {str(e)}'
        return index()

if __name__ == '__main__':
    init_db()
    print("\n" + "="*60)
    print(" SQL Injection CTF Challenge Started!")
    print("="*60)
    print("\nChallenge: 'The Unbreakable WAF'")
    print("\n Description:")
    print("   Our overconfident security team deployed a 'state-of-the-art'")
    print("   Web Application Firewall. They claim it's impossible to bypass.")
    print("   Your mission: Prove them wrong and capture the admin's flag!")
    print("\n Objective: Bypass the WAF and login as administrator")
    print(" Flag Format: FOS{...}")
    print(" Difficulty: Intermediate/Hard")
    print("\n Hint: When the front door is locked, try the window...")
    print("   Think about SQLi techniques that don't rely on common keywords.")
    print("\n" + "="*60 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5001)
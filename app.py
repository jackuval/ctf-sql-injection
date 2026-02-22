from flask import Flask, request, render_template_string, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'supersecretkey'

DATABASE = 'users.db'

def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    # Add a dummy user
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES ('admin', 'p4ssw0rd123')")
    except sqlite3.IntegrityError:
        pass # User already exists
    conn.commit()
    conn.close()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<body>
    <h2>Login</h2>
    {% with messages = get_flashed_messages() %}
      {% if messages %}
        <ul>
        {% for message in messages %}
          <li>{{ message }}</li>
        {% endfor %}
        </ul>
      {% endif %}
    {% endwith %}
    <form method="post">
        Username: <input type="text" name="username"><br>
        Password: <input type="password" name="password"><br>
        <input type="submit" value="Login">
    </form>
</body>
</html>
"""

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        # VULNERABILITY: SQL query is built by concatenating strings
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        flash(f"Executing query: {query}")

        try:
            cursor.execute(query)
            user = cursor.fetchone()
            if user:
                flash("Login Successful! The flag is: flag{sql_1nj3ct10n_is_d4ng3r0us}")
            else:
                flash("Invalid username or password")
        except sqlite3.Error as e:
            flash(f"Database error: {e}")
        finally:
            conn.close()
    return render_template_string(HTML_TEMPLATE)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5002)

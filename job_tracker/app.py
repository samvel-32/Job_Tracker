from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# ------------------ DATABASE ------------------
def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            role TEXT,
            status TEXT,
            date_applied TEXT,
            link TEXT,
            notes TEXT
        )
    ''')
    conn.commit()
    conn.close()


# ------------------ SMART FUNCTION ------------------
def extract_company(link):
    if "naukri" in link:
        return "Naukri Listing"
    elif "indeed" in link:
        return "Indeed Listing"
    else:
        return "Unknown Company"


# ------------------ HOME (SEARCH + DASHBOARD) ------------------
@app.route('/')
def index():
    search = request.args.get('search', '')

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if search:
        cur.execute("SELECT * FROM jobs WHERE company LIKE ? OR role LIKE ?",
                    ('%' + search + '%', '%' + search + '%'))
    else:
        cur.execute("SELECT * FROM jobs")

    jobs = cur.fetchall()

    # Dashboard
    cur.execute("SELECT COUNT(*) FROM jobs")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM jobs WHERE status='Applied'")
    applied = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM jobs WHERE status='Interview'")
    interview = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM jobs WHERE status='Rejected'")
    rejected = cur.fetchone()[0]

    conn.close()

    return render_template('index.html',
                           jobs=jobs,
                           total=total,
                           applied=applied,
                           interview=interview,
                           rejected=rejected)


# ------------------ ADD JOB ------------------
@app.route('/add', methods=['GET', 'POST'])
def add_job():
    if request.method == 'POST':
        link = request.form['link']
        company = request.form['company'] or extract_company(link)
        role = request.form['role']
        status = request.form['status']
        date = request.form['date']
        notes = request.form['notes']

        conn = sqlite3.connect('database.db')
        cur = conn.cursor()
        cur.execute("INSERT INTO jobs (company, role, status, date_applied, link, notes) VALUES (?, ?, ?, ?, ?, ?)",
                    (company, role, status, date, link, notes))
        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add_job.html')


# ------------------ DELETE ------------------
@app.route('/delete/<int:id>')
def delete_job(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute("DELETE FROM jobs WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')


# ------------------ EDIT ------------------
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_job(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if request.method == 'POST':
        company = request.form['company']
        role = request.form['role']
        status = request.form['status']

        cur.execute("UPDATE jobs SET company=?, role=?, status=? WHERE id=?",
                    (company, role, status, id))
        conn.commit()
        conn.close()
        return redirect('/')

    cur.execute("SELECT * FROM jobs WHERE id=?", (id,))
    job = cur.fetchone()
    conn.close()

    return render_template('edit_job.html', job=job)


# ------------------ RUN ------------------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)
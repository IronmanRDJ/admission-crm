from datetime import date, datetime
from functools import wraps
import csv, io, os, sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, Response, g
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get('DATABASE_PATH', os.path.join(BASE_DIR, '..', 'admissions.db'))
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-only-change-this-secret')

STATUSES = ['New Enquiry', 'Contacted', 'Interested', 'Application Started', 'Documents Pending', 'Verified', 'Admitted', 'Not Interested']
COURSES = ['Computer Engineering', 'Information Technology', 'Mechanical Engineering', 'Civil Engineering', 'Electronics & Telecommunication', 'Artificial Intelligence & Data Science']
SOURCES = ['Website', 'Walk-in', 'Phone', 'Education Fair', 'Referral', 'Social Media']


def db():
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys = ON')
    return g.db

@app.teardown_appcontext
def close_db(_error=None):
    conn = g.pop('db', None)
    if conn is not None: conn.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript('''
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
      role TEXT NOT NULL DEFAULT 'Counsellor', created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS leads (
      id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL, phone TEXT NOT NULL,
      email TEXT, city TEXT, course TEXT NOT NULL, source TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'New Enquiry', assigned_to TEXT,
      notes TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS followups (
      id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
      due_date TEXT NOT NULL, channel TEXT NOT NULL, outcome TEXT, completed INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS activity_log (
      id INTEGER PRIMARY KEY AUTOINCREMENT, lead_id INTEGER, actor TEXT, action TEXT NOT NULL, created_at TEXT NOT NULL
    );
    ''')
    # Demo account; change credentials before any real deployment.
    if not conn.execute('SELECT 1 FROM users WHERE username=?', ('admin',)).fetchone():
        conn.execute('INSERT INTO users(username,password_hash,role,created_at) VALUES(?,?,?,?)',
                     ('admin', generate_password_hash('ChangeMe123!'), 'Administrator', datetime.now().isoformat(timespec='seconds')))
    if conn.execute('SELECT COUNT(*) FROM leads').fetchone()[0] == 0:
        now = datetime.now().isoformat(timespec='seconds')
        demo = [
          ('Aarav Patil','9876501001','aarav@example.test','Pune',COURSES[0],'Website','Interested','Counsellor A','Interested in placements and curriculum.'),
          ('Ananya Deshmukh','9876501002','ananya@example.test','Nashik',COURSES[5],'Education Fair','Application Started','Counsellor B','Requested application guidance.'),
          ('Rohan Kulkarni','9876501003','rohan@example.test','Satara',COURSES[2],'Walk-in','Documents Pending','Counsellor A','Awaiting document checklist.'),
          ('Sara Shaikh','9876501004','sara@example.test','Pune',COURSES[1],'Social Media','New Enquiry','Counsellor B','Prefers afternoon calls.'),
          ('Om Jadhav','9876501005','om@example.test','Kolhapur',COURSES[4],'Referral','Admitted','Counsellor A','Demo record for dashboard.')]
        conn.executemany('''INSERT INTO leads(full_name,phone,email,city,course,source,status,assigned_to,notes,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?)''', [(*r,now,now) for r in demo])
        conn.commit()
    conn.close()


def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get('user_id'): return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapped


def log_activity(lead_id, action):
    db().execute('INSERT INTO activity_log(lead_id,actor,action,created_at) VALUES(?,?,?,?)',
                 (lead_id, session.get('username','system'), action, datetime.now().isoformat(timespec='seconds')))
    db().commit()

@app.context_processor
def inject_globals():
    return {'statuses': STATUSES, 'courses': COURSES, 'sources': SOURCES, 'today': date.today().isoformat()}

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = db().execute('SELECT * FROM users WHERE username=?', (request.form.get('username','').strip(),)).fetchone()
        if user and check_password_hash(user['password_hash'], request.form.get('password','')):
            session.clear(); session.update(user_id=user['id'], username=user['username'], role=user['role'])
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('login'))

@app.route('/')
@login_required
def dashboard():
    conn = db()
    total = conn.execute('SELECT COUNT(*) FROM leads').fetchone()[0]
    admitted = conn.execute("SELECT COUNT(*) FROM leads WHERE status='Admitted'").fetchone()[0]
    active = conn.execute("SELECT COUNT(*) FROM leads WHERE status NOT IN ('Admitted','Not Interested')").fetchone()[0]
    pending = conn.execute('SELECT COUNT(*) FROM followups WHERE completed=0 AND due_date<=?', (today_iso(),)).fetchone()[0]
    by_status = conn.execute('SELECT status, COUNT(*) AS count FROM leads GROUP BY status ORDER BY count DESC').fetchall()
    by_course = conn.execute('SELECT course, COUNT(*) AS count FROM leads GROUP BY course ORDER BY count DESC').fetchall()
    recent = conn.execute('SELECT * FROM leads ORDER BY updated_at DESC LIMIT 7').fetchall()
    return render_template('dashboard.html', total=total, admitted=admitted, active=active, pending=pending,
                           by_status=by_status, by_course=by_course, recent=recent,
                           conversion=round(admitted*100/total) if total else 0)

def today_iso(): return date.today().isoformat()

@app.route('/leads')
@login_required
def leads():
    q = request.args.get('q','').strip(); status = request.args.get('status',''); course = request.args.get('course','')
    sql = 'SELECT * FROM leads WHERE 1=1'; args=[]
    if q:
        sql += ' AND (full_name LIKE ? OR phone LIKE ? OR email LIKE ?)'; args += [f'%{q}%']*3
    if status: sql += ' AND status=?'; args.append(status)
    if course: sql += ' AND course=?'; args.append(course)
    sql += ' ORDER BY updated_at DESC'
    rows = db().execute(sql,args).fetchall()
    return render_template('leads.html', leads=rows, q=q, selected_status=status, selected_course=course)

@app.route('/leads/new', methods=['GET','POST'])
@login_required
def new_lead():
    if request.method == 'POST':
        name=request.form.get('full_name','').strip(); phone=request.form.get('phone','').strip(); course=request.form.get('course','')
        if not name or not phone or course not in COURSES:
            flash('Name, phone and a valid course are required.','danger')
            return render_template('lead_form.html', lead=None)
        now=datetime.now().isoformat(timespec='seconds')
        cur=db().execute('''INSERT INTO leads(full_name,phone,email,city,course,source,status,assigned_to,notes,created_at,updated_at)
          VALUES(?,?,?,?,?,?,?,?,?,?,?)''',(name,phone,request.form.get('email','').strip(),request.form.get('city','').strip(),course,
          request.form.get('source','Website'),request.form.get('status','New Enquiry'),request.form.get('assigned_to','').strip(),request.form.get('notes','').strip(),now,now))
        db().commit(); log_activity(cur.lastrowid,'Lead created'); flash('Enquiry added successfully.','success')
        return redirect(url_for('lead_detail', lead_id=cur.lastrowid))
    return render_template('lead_form.html', lead=None)

@app.route('/leads/<int:lead_id>')
@login_required
def lead_detail(lead_id):
    lead=db().execute('SELECT * FROM leads WHERE id=?',(lead_id,)).fetchone()
    if not lead: return render_template('404.html'),404
    followups=db().execute('SELECT * FROM followups WHERE lead_id=? ORDER BY due_date',(lead_id,)).fetchall()
    activities=db().execute('SELECT * FROM activity_log WHERE lead_id=? ORDER BY created_at DESC LIMIT 15',(lead_id,)).fetchall()
    return render_template('lead_detail.html',lead=lead,followups=followups,activities=activities)

@app.route('/leads/<int:lead_id>/update', methods=['GET','POST'])
@login_required
def update_lead(lead_id):
    lead=db().execute('SELECT * FROM leads WHERE id=?',(lead_id,)).fetchone()
    if not lead: return render_template('404.html'),404
    if request.method=='POST':
        status=request.form.get('status','New Enquiry')
        if status not in STATUSES: status='New Enquiry'
        db().execute('''UPDATE leads SET full_name=?,phone=?,email=?,city=?,course=?,source=?,status=?,assigned_to=?,notes=?,updated_at=? WHERE id=?''',
          (request.form.get('full_name','').strip(),request.form.get('phone','').strip(),request.form.get('email','').strip(),request.form.get('city','').strip(),
           request.form.get('course'),request.form.get('source'),status,request.form.get('assigned_to','').strip(),request.form.get('notes','').strip(),datetime.now().isoformat(timespec='seconds'),lead_id))
        db().commit(); log_activity(lead_id,'Lead details updated'); flash('Lead updated.','success')
        return redirect(url_for('lead_detail',lead_id=lead_id))
    return render_template('lead_form.html',lead=lead)

@app.route('/leads/<int:lead_id>/followups', methods=['POST'])
@login_required
def add_followup(lead_id):
    if not db().execute('SELECT 1 FROM leads WHERE id=?',(lead_id,)).fetchone(): return render_template('404.html'),404
    due=request.form.get('due_date',''); channel=request.form.get('channel','Call')
    if not due: flash('Please select a follow-up date.','danger')
    else:
        db().execute('INSERT INTO followups(lead_id,due_date,channel,outcome,created_at) VALUES(?,?,?,?,?)',
                     (lead_id,due,channel,request.form.get('outcome','').strip(),datetime.now().isoformat(timespec='seconds')))
        db().commit(); log_activity(lead_id,'Follow-up scheduled'); flash('Follow-up scheduled.','success')
    return redirect(url_for('lead_detail',lead_id=lead_id))

@app.route('/followups/<int:followup_id>/complete',methods=['POST'])
@login_required
def complete_followup(followup_id):
    row=db().execute('SELECT lead_id FROM followups WHERE id=?',(followup_id,)).fetchone()
    if row:
        db().execute('UPDATE followups SET completed=1 WHERE id=?',(followup_id,)); db().commit()
        log_activity(row['lead_id'],'Follow-up marked complete')
    return redirect(request.referrer or url_for('dashboard'))

@app.route('/reports/export.csv')
@login_required
def export_csv():
    rows=db().execute('SELECT id,full_name,phone,email,city,course,source,status,assigned_to,created_at,updated_at FROM leads ORDER BY id').fetchall()
    output=io.StringIO(); writer=csv.writer(output)
    writer.writerow(rows[0].keys() if rows else ['id','full_name','phone','email','city','course','source','status','assigned_to','created_at','updated_at'])
    for row in rows: writer.writerow(tuple(row))
    return Response('\ufeff'+output.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=admission_leads.csv'})

@app.errorhandler(404)
def not_found(_): return render_template('404.html'),404

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0',port=int(os.environ.get('PORT',5000)),debug=os.environ.get('FLASK_DEBUG')=='1')

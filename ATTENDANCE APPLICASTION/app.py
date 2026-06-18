from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS, cross_origin
import json
import os
import pandas as pd
from datetime import datetime
import io

"""
B.E Section (079) 23267546 

1515491072775452

Harshmevada@123



# student login
250893131044.ce24@sltiet.edu.in

sltiet@123

# admin login
ankit.ce@sltiet.edu.in
computer@sltiet.edu.in
rinkal.ce@sltiet.edu.in
paresh.ce@sltiet.edu.in

admin@123

# all accoding

Enroll :- 258903131012 
Password :- GhediyaKhushi@2005
"""

app = Flask(__name__, static_folder='www', template_folder='templates')
CORS(app, resources={r"/*": {"origins": "*", "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"], "allow_headers": ["Content-Type", "Authorization", "Accept"], "supports_credentials": False}})

# Configuration
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'pdf'}
ATTENDANCE_FILE = 'attendance_data.json'
ACADEMIC_FILE = 'academic_data.json'
STUDENTS_FILE = 'students_data.json'
TEACHERS_FILE = 'teachers_data.json'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_data():
    if os.path.exists(ATTENDANCE_FILE):
        with open(ATTENDANCE_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(ATTENDANCE_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def load_students():
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, 'r') as f:
            return json.load(f)
    return []

def load_teachers():
    if os.path.exists(TEACHERS_FILE):
        with open(TEACHERS_FILE, 'r') as f:
            return json.load(f)
    return []

def save_teachers(data):
    with open(TEACHERS_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def save_students(data):
    with open(STUDENTS_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def load_academic_data():
    if os.path.exists(ACADEMIC_FILE):
        with open(ACADEMIC_FILE, 'r') as f:
            return json.load(f)
    return {"timetable": {}, "calendar": None, "syllabus": None}

def save_academic_data(data):
    with open(ACADEMIC_FILE, 'w') as f:
        json.dump(data, f, indent=4)

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/role')
def role():
    return render_template('role.html')

@app.route('/logout')
def logout():
    return render_template('login.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/student_management')
def student_management():
    return render_template('student_management.html')

@app.route('/student')
def student():
    return render_template('student.html')

@app.route('/faculty_dashboard')
def faculty_dashboard():
    return render_template('teacher.html')

@app.route('/teacher')
def teacher():
    return render_template('teacher.html')

@app.route('/attendance')
def attendance():
    return render_template('attendance.html')

@app.route('/teacher/attendance')
def teacher_entry():
    return render_template('teacher_attendance.html')

@app.route('/teacher/fill_attendance')
def fill_attendance():
    date = request.args.get('date')
    slot = request.args.get('slot')
    if not date or not slot:
        return "Missing date or slot", 400
    return render_template('fill_attendance.html', date=date, slot=slot)

@app.route('/mid_exam')
def mid_exam():
    return render_template('mid_exam.html')

@app.route('/F_mid_exam')
def f_mid_exam():
    return render_template('F_mid_exam.html')

@app.route('/fees')
def fees():
    return render_template('fees.html')

@app.route('/fee_receipt')
def fee_receipt():
    return render_template('FeeReceipt.html')

@app.route('/leave_application')
def leave_application():
    return render_template('leave_application.html')

@app.route('/leave_approvals')
def leave_approvals():
    return render_template('leave_approvals.html')

# API for handling attendance
@app.route('/api/attendance', methods=['GET', 'POST'])
def handle_attendance():
    if request.method == 'POST':
        data = request.json
        # Expected format: { "date": "...", "slot": "slot1", "attendance": { "roll1": "P", "roll2": "A" } }
        all_attendance = load_data()
        date = data.get('date')
        slot = data.get('slot')
        student_attendance = data.get('attendance', {})
        
        if date and slot:
            if date not in all_attendance or not isinstance(all_attendance[date], dict):
                all_attendance[date] = {}
            all_attendance[date][slot] = student_attendance
            save_data(all_attendance)
            return jsonify({"status": "success", "message": "Attendance saved successfully"})
        return jsonify({"status": "error", "message": "Missing date or slot"}), 400
    else:
        roll_no = request.args.get('roll_no')
        all_attendance = load_data()
        if roll_no:
            # Filter attendance for one student
            filtered = {}
            for date, day_data in all_attendance.items():
                filtered[date] = []
                # Map back to 5 slots list (as Slot6 is removed)
                for i in range(1, 6):
                    slot_key = f"slot{i}"
                    status = ""
                    if isinstance(day_data, dict):
                        slot_content = day_data.get(slot_key, {})
                        if isinstance(slot_content, dict):
                            status = slot_content.get(roll_no, "")
                    filtered[date].append(status)
            return jsonify(filtered)
        return jsonify(all_attendance)

@app.route('/api/students', methods=['GET'])
def get_students():
    return jsonify(load_students())

@app.route('/api/delete_student', methods=['POST'])
def delete_student():
    try:
        data = request.json
        roll = data.get('roll')
        if not roll:
            return jsonify({"status": "error", "message": "Missing roll number"}), 400
        
        students = load_students()
        original_count = len(students)
        students = [s for s in students if str(s.get('roll')) != str(roll)]
        
        if len(students) < original_count:
            save_students(students)
            return jsonify({"status": "success", "message": "Student record deleted"})
        else:
            return jsonify({"status": "error", "message": "Student not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/clear_students', methods=['POST'])
def clear_students():
    try:
        save_students([])
        return jsonify({"status": "success", "message": "All student records cleared"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/upload_students', methods=['POST'])
def upload_students():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400
    
    try:
        df = pd.read_excel(file)
        # Drop rows where all elements are NaN
        df = df.dropna(how='all')
        
        # Robust Data-Driven Column Detection
        best_roll_col = None
        best_name_col = None
        max_roll_score = 0
        max_name_score = 0

        for col in df.columns:
            col_data = df[col].dropna().astype(str).tolist()
            if not col_data: continue
            
            roll_score = 0
            name_score = 0
            
            for val in col_data:
                val = val.strip()
                if not val or val.lower() == 'nan': continue
                
                # Check if looks like Enrollment Number (long string, mostly digits or specific prefixes)
                if len(val) >= 6 and (val.isdigit() or val.upper().startswith('BE') or val.upper().startswith('ME')):
                    roll_score += 1
                elif len(val) >= 4 and any(c.isdigit() for c in val) and not ' ' in val:
                    roll_score += 0.5
                    
                # Check if looks like Student Name (mostly letters, no numbers, often has spaces)
                if len(val) > 3 and not any(c.isdigit() for c in val):
                    alpha_count = sum(c.isalpha() for c in val)
                    if alpha_count > len(val) * 0.5:
                        name_score += 1 if ' ' in val else 0.5

            if roll_score > max_roll_score:
                max_roll_score = roll_score
                best_roll_col = col
                
            if name_score > max_name_score:
                max_name_score = name_score
                best_name_col = col

        # Fallbacks if extraction totally failed
        if best_roll_col is None and len(df.columns) > 1: best_roll_col = df.columns[1]
        if best_name_col is None and len(df.columns) > 2: best_name_col = df.columns[2]
        if best_name_col is None and len(df.columns) == 2 and best_roll_col == df.columns[0]: best_name_col = df.columns[1]
        
        # for i in range(Stu_ID,Stu_name,Stu_enrollment_no)Keywords to skip (header/title rows getting parsed){coloring:"Teacher",Testing: "Student"}
        skip_words = ['name', 'enroll', 'roll', 'sr', 'no', 'student', 'department', 'list']

        formatted_students = []
        for _, row in df.iterrows():
            roll = str(row[best_roll_col]).strip() if best_roll_col is not None else ""
            name = str(row[best_name_col]).strip() if best_name_col is not None else ""
            
            if roll.lower() == 'nan': roll = ""
            if name.lower() == 'nan': name = ""
            
            if not roll and not name: continue
            
            # Skip rows where the extracted "roll" or "name" is actually a header word
            if any(w in roll.lower() for w in skip_words) or any(w in name.lower() for w in skip_words):
                continue
                
            formatted_students.append({
                    "name": name,
                    "roll": roll,
                    "class": ""
                })
        
        save_students(formatted_students)
        return jsonify({"status": "success", "count": len(formatted_students)})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/upload_teachers', methods=['POST'])
def upload_teachers():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400
    try:
        df = pd.read_excel(file)
        # Expect columns 'Email' and 'Password' (case‑insensitive)
        email_col = None
        password_col = None
        for col in df.columns:
            lc = str(col).lower()
            if 'email' in lc:
                email_col = col
            if 'pass' in lc:
                password_col = col
        if not email_col or not password_col:
            return jsonify({"status": "error", "message": "Required columns not found"}), 400
        teachers = []
        for _, row in df.iterrows():
            email = str(row[email_col]).strip()
            pwd = str(row[password_col]).strip()
            if email and pwd:
                teachers.append({"email": email, "password": pwd})
        save_teachers(teachers)
        return jsonify({"status": "success", "count": len(teachers)})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/export_attendance')
def export_attendance():
    date = request.args.get('date')
    slot = request.args.get('slot')
    if not (date and slot):
        return "Missing date or slot", 400
        
    all_attendance = load_data()
    students = load_students()
    
    date_data = all_attendance.get(date, {})
    if not isinstance(date_data, dict):
        # Fallback if old list format exists
        attendance_map = {}
    else:
        attendance_map = date_data.get(slot, {})
        if not isinstance(attendance_map, dict):
            attendance_map = {}
    
    export_data = []
    for s in students:
        status = attendance_map.get(s['roll'], 'R')
        export_data.append({
            "Enrollment No": s['roll'],
            "Name": s['name'],
            "Class": s['class'],
            "Date": date,
            "Slot": slot,
            "Status": status
        })
        
    df = pd.DataFrame(export_data)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Attendance')
    output.seek(0)
    
    return send_file(output, as_attachment=True, download_name=f'Attendance_{date}_{slot}.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@cross_origin()
@app.route('/api/login', methods=['POST', 'OPTIONS'])
def login_api():
    data = request.json
    email = data.get('email')
    password = data.get('pass') or data.get('password')
    
    email = email.strip() if isinstance(email, str) else ''
    password = password.strip() if isinstance(password, str) else ''
    
    # Teacher login - now loaded from teachers_data.json
    teachers = load_teachers()
    # Expected each teacher dict to have 'email' and 'password' keys
    matching_teacher = next((t for t in teachers if t.get('email', '').lower() == email.lower()), None)
    if matching_teacher and matching_teacher.get('password') == password:
        return jsonify({"status": "success", "role": "teacher", "redirect": "/faculty_dashboard"})
    
    # Student login (enrollment validation)
    # Accept both full email and plain enrollment number input
    enrollment = None
    if email:
        if email.lower().endswith(".ce24@sltiet.edu.in") and password == "sltiet@123":
            enrollment = email.lower().replace(".ce24@sltiet.edu.in", "")
        elif email.isdigit() and password == "sltiet@123":
            # Assume plain enrollment number provided
            enrollment = email
    if enrollment:
        # Verify enrollment exists in uploaded student records
        try:
            students = load_students()
            # If no students loaded, attempt to load from default Excel file
            if not students:
                try:
                    excel_path = os.path.join(app.root_path, 'students.xlsx')
                    if os.path.exists(excel_path):
                        df = pd.read_excel(excel_path)
                        # Reuse existing logic to extract roll and name columns
                        best_roll_col = None
                        best_name_col = None
                        max_roll_score = 0
                        max_name_score = 0
                        for col in df.columns:
                            col_data = df[col].dropna().astype(str).tolist()
                            if not col_data:
                                continue
                            roll_score = 0
                            name_score = 0
                            for val in col_data:
                                val = val.strip()
                                if len(val) >= 6 and (val.isdigit() or val.upper().startswith('BE') or val.upper().startswith('ME')):
                                    roll_score += 1
                                if len(val) > 3 and not any(c.isdigit() for c in val):
                                    name_score += 1 if ' ' in val else 0.5
                            if roll_score > max_roll_score:
                                max_roll_score = roll_score
                                best_roll_col = col
                            if name_score > max_name_score:
                                max_name_score = name_score
                                best_name_col = col
                        formatted_students = []
                        for _, row in df.iterrows():
                            roll = str(row[best_roll_col]).strip() if best_roll_col else ''
                            name = str(row[best_name_col]).strip() if best_name_col else ''
                            if roll and name:
                                formatted_students.append({'roll': roll, 'name': name, 'class': ''})
                        save_students(formatted_students)
                        students = formatted_students
                except Exception as e:
                    print('Failed to load students from Excel:', e)
            
            if not any(str(s.get('roll')) == str(enrollment) for s in students):
                return jsonify({"status": "error", "message": "Enrollment not found"}), 401
            # Retrieve student name if available
            student_record = next((s for s in students if str(s.get('roll')) == str(enrollment)), None)
            student_name = student_record.get('name') if student_record else "Student"
        except Exception:
            student_name = "Student"
        return jsonify({
            "status": "success",
            "role": "student",
            "roll": enrollment,
            "name": student_name,
            "redirect": "/student"
        })
    return jsonify({"status": "error", "message": "Invalid credentials"}), 401

@app.route('/login', methods=['POST'])
def login_post():
    """Handle login POST requests from mobile app and delegate to login_api"""
    return login_api()

@app.route('/api/upload_academic', methods=['POST'])
def upload_academic():
    category = request.form.get('category')
    semester = request.form.get('semester')
    subject = request.form.get('subject')
    
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        filename = f"{category}_{semester}_{subject}_{file.filename}" if subject else (f"{category}_{semester}_{file.filename}" if semester else f"{category}_{file.filename}")
        # Clean filename
        filename = filename.replace(' ', '_')
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        rel_path = '/static/uploads/' + filename
        academic_data = load_academic_data()
        
        if category == 'timetable':
            if 'timetable' not in academic_data:
                academic_data['timetable'] = {}
            academic_data['timetable'][semester] = rel_path
        elif category == 'calendar':
            academic_data['calendar'] = rel_path
        elif category == 'syllabus':
            academic_data['syllabus'] = rel_path
        elif category == 'mid_paper':
            if 'mid_papers' not in academic_data:
                academic_data['mid_papers'] = {}
            if semester not in academic_data['mid_papers']:
                academic_data['mid_papers'][semester] = {}
            academic_data['mid_papers'][semester][subject] = rel_path
            
        save_academic_data(academic_data)
        return jsonify({"status": "success", "message": "File uploaded successfully", "path": rel_path})
    
    return jsonify({"status": "error", "message": "File type not allowed"}), 400

@app.route('/api/academic_data', methods=['GET'])
def get_academic_data():
    return jsonify(load_academic_data())

# New endpoint to update student name
@app.route('/api/update_student', methods=['POST'])
def update_student():
    data = request.json
    roll = data.get('roll')
    name = data.get('name')
    if not roll or not name:
        return jsonify({'status': 'error', 'message': 'Missing roll or name'}), 400
    students = load_students()
    updated = False
    for s in students:
        if str(s.get('roll')) == str(roll):
            s['name'] = name
            updated = True
            break
    if updated:
        save_students(students)
        return jsonify({'status': 'success', 'message': 'Student name updated'})
    else:
        return jsonify({'status': 'error', 'message': 'Student not found'}), 404

if __name__ == '__main__':
    print("SLTIET Attendance Application Starting...")
    app.run(host='0.0.0.0', debug=True, port=5000)


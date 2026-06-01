from app.db import Database
from app import ui

def search_lectures(db: Database):
    ui.header("Search Lectures")
    term = ui.ask("Search term (name, topic, room, date, ID)")
    if not term:
        ui.warn("Search term cannot be empty.")
        return

    rows = db.search_lectures(term)
    if not rows:
        ui.info(f"No lectures found for '{term}'.")
    else:
        ui.lectures_table(rows)
        ui.info(f"{len(rows)} lecture(s) found.")

def grade_student(db: Database):
    ui.header("Grade Student")

    search = ui.ask("Student name or matriculation number")
    if not search:
        ui.warn("Input cannot be empty.")
        return

    students = db.find_student(search)
    if not students:
        ui.error(f"No student found matching '{search}'.")
        return

    if len(students) == 1:
        student = students[0]
        ui.info(f"Found: {student['name']} ({student['matNr']})")
    else:
        ui.students_table(students)
        idx = ui.pick_from_list("student", len(students))
        if idx is None:
            return
        student = students[idx]

    mat_nr = student["matNr"]

    exams = db.get_registered_exams(mat_nr)
    if not exams:
        ui.warn(f"{student['firstName']} {student['lastName']} is not registered for any exam.")
        return

    ui.exams_table(exams)

    idx = ui.pick_from_list("exam", len(exams))
    if idx is None:
        return
    exam = exams[idx]

    room_info = f" — {exam['room']}" if exam.get('room') else ""
    ui.info(f"Grading {student['name']} for: {exam['subject']} on {exam['date']}{room_info}")
    try:
        grade = ui.ask_float("Enter grade")
    except Exception:
        ui.error("Invalid grade value.")
        return

    if not ui.confirm(f"Set grade {grade} for {student['name']}?"):
        ui.info("Cancelled.")
        return

    ok = db.grade_student(mat_nr, exam["examId"], grade)
    if ok:
        ui.success(f"Grade {grade} saved for {student['name']} — {exam['subject']}.")
    else:
        ui.error("Could not save grade. The student may no longer be registered for that exam.")

def delete_node_feature(db: Database):
    ui.header("Delete Node")

    label = ui.ask("Node type to delete (Student, Professor, Lecture, Exam)", default="Student")
    prop_name = ui.ask(f"Property name to identify the {label} (e.g., matriculationNumber, name, id)", default="name")
    prop_val = ui.ask(f"Value for {prop_name}")

    if not prop_val:
        ui.warn("Value cannot be empty.")
        return

    ui.warn(f"You are about to permanently delete the {label} with {prop_name} = '{prop_val}'.")

    reason = ui.ask("Reason for deletion (required)")
    if not reason:
        ui.error("A reason must be provided.")
        return

    if not ui.confirm("Are you sure? This cannot be undone"):
        ui.info("Deletion cancelled.")
        return

    try:
        ok = db.delete_node(label, prop_name, prop_val, reason)
        if ok:
            ui.success(f"{label} deleted. A Notification node has been created.")
        else:
            ui.error(f"Deletion failed — node may not exist or property mismatch.")
    except Exception as e:
        ui.error(f"Error deleting node: {e}")

def view_notifications(db: Database):
    ui.header("Deletion Notifications")
    rows = db.list_notifications()
    if not rows:
        ui.info("No notifications found yet.")
    else:
        ui.notifications_table(rows)
        ui.info(f"{len(rows)} notification(s) on record.")

def manage_participants(db: Database):
    ui.header("Manage Lecture Participants")

    term = ui.ask("Enter Lecture ID or Topic to search")
    if not term:
        return

    lectures = db.search_lectures(term)
    if not lectures:
        ui.error("No lectures found.")
        return

    if len(lectures) == 1:
        lecture = lectures[0]
    else:
        ui.lectures_table(lectures)
        idx = ui.pick_from_list("lecture", len(lectures))
        if idx is None:
            return
        lecture = lectures[idx]

    lecture_id = lecture["lectureId"]
    ui.info(f"Selected Lecture: {lecture['topic']} ({lecture_id})")

    while True:
        participants = db.get_lecture_participants(lecture_id)
        if not participants:
            ui.info("No participants currently registered.")
        else:
            ui.participants_table(participants)

        action = ui.ask("Action: [1] Add participant, [2] Edit participant, [0] Back", default="0")

        if action == "0":
            break
        elif action == "1":
            mat_nr = ui.ask("Enter student's matriculation number to add")
            if mat_nr:
                if db.add_participant_to_lecture(lecture_id, mat_nr):
                    ui.success("Student added to lecture.")
                else:
                    ui.error("Could not add student. Check if matriculation number exists.")
        elif action == "2":
            if not participants:
                ui.warn("No participants to edit.")
                continue
            idx = ui.pick_from_list("participant to edit", len(participants))
            if idx is not None:
                p = participants[idx]
                ui.info(f"Editing {p['name']} ({p['matNr']})")
                new_mat = ui.ask("New matriculation number", default=p['matNr'])
                new_name = ui.ask("New name", default=p['name'])
                if db.update_student_data(p['matNr'], new_mat, new_name):
                    ui.success("Student data updated.")
                else:
                    ui.error("Failed to update student data.")
        else:
            ui.warn("Invalid action.")

def check_person_connection(db: Database):
    ui.header("Check Connection Between People")

    name_a = ui.ask("Enter name of Person A")
    name_b = ui.ask("Enter name of Person B")

    if not name_a or not name_b:
        ui.warn("Both names are required.")
        return

    conn = db.get_person_connection(name_a, name_b)

    if conn == "classmates":
        ui.success(f"{name_a} and {name_b} are classmates (they hear the same lecture).")
    elif conn == "colleagues":
        ui.success(f"{name_a} and {name_b} are colleagues (they teach the same lecture).")
    else:
        ui.info(f"{name_a} and {name_b} do not have a classmate or colleague connection.")

def find_any_path(db: Database):
    ui.header("Find Shortest Paths")

    name_a = ui.ask("Enter name/id/topic of Node A")
    name_b = ui.ask("Enter name/id/topic of Node B")

    if not name_a or not name_b:
        ui.warn("Both identifiers are required.")
        return

    paths = db.get_all_shortest_paths(name_a, name_b)

    if not paths:
        ui.info(f"No paths found between '{name_a}' and '{name_b}'.")
    else:
        ui.paths_table(paths)
        ui.info(f"Found {len(paths)} path(s).")

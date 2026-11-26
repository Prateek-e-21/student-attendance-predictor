import attendance_logic as logic

ADMINS = {
    "admin": "admin123",
    "ms_admin": "ms123",
}

STUDENTS = {
}

SUBJECTS = ["Python", "Maths", "Physics", "Digital Design"]


def pick_student(records):
    all_students = dict(STUDENTS)
    for rec in records:
        all_students[rec["id"]] = rec["name"]
    items = sorted(all_students.items())

    print("\nSelect Student:")
    for i, (sid, name) in enumerate(items, 1):
        print(f"{i}. {sid} - {name}")
    print("0. Enter new student")

    choice = input("Choice: ").strip()
    if choice == "0":
        sid = input("Student ID: ").strip()
        name = input("Student Name: ").strip()
        if not sid or not name:
            print("Student ID and Name cannot be empty.")
            return "", ""
        return sid, name
    if choice.isdigit() and 1 <= int(choice) <= len(items):
        return items[int(choice) - 1]
    print("Invalid choice.")
    return "", ""


def pick_subject(records):
    items = list(SUBJECTS)
    for rec in records:
        if rec["subject"] not in items:
            items.append(rec["subject"])

    print("\nSelect Subject:")
    for i, subj in enumerate(items, 1):
        print(f"{i}. {subj}")
    print("0. Enter new subject")

    choice = input("Choice: ").strip()
    if choice == "0":
        subj = input("Subject Name: ").strip()
        if not subj:
            print("Subject cannot be empty.")
        return subj
    if choice.isdigit() and 1 <= int(choice) <= len(items):
        return items[int(choice) - 1]
    print("Invalid choice.")
    return ""


def show_student_attendance(student_rows):
    name = student_rows[0]["name"]
    sid = student_rows[0]["id"]
    print(f"\n--- {name} ({sid}) | Minimum: {logic.MIN_PCT}% ---")
    for rec in student_rows:
        pct, status, _ = logic.calculate_shortage(rec["attended"], rec["held"])
        pct_text = "N/A" if pct is None else f"{pct:.1f}%"
        print(f"{rec['subject']}: {rec['attended']}/{rec['held']} ({pct_text}) -> {status}")


def add_subject(records):
    sid, name = pick_student(records)
    if not sid or not name:
        return
    subject = pick_subject(records)
    if not subject:
        return
    if logic.find_record(records, sid, subject):
        print("This student already has that subject.")
        return

    records.append({"id": sid, "name": name, "subject": subject, "held": 0, "attended": 0})
    logic.save_records(records)
    print(f"Added {subject} for {name} ({sid}).")


def remove_subject(records):
    print("\n1. Remove for one student\n2. Remove for all students")
    mode = input("Choice (1 or 2): ").strip()

    if mode == "1":
        sid = input("Student ID: ").strip()
        subject = input("Subject Name: ").strip()
        rec = logic.find_record(records, sid, subject)
        if not rec:
            print("Record not found.")
            return
        records.remove(rec)
        logic.save_records(records)
        print(f"Removed {rec['subject']} for {rec['name']}.")

    elif mode == "2":
        subject = input("Subject Name: ").strip()
        removed = 0
        for rec in list(records):
            if rec["subject"].lower() == subject.lower():
                records.remove(rec)
                removed += 1
        if removed == 0:
            print("Subject not found.")
        else:
            logic.save_records(records)
            print(f"Removed {subject} from {removed} record(s).")
    else:
        print("Invalid choice.")


def mark_attendance(records):
    sid, _ = pick_student(records)
    if not sid:
        return
    rows = logic.get_student_records(records, sid)
    if not rows:
        print("Student not found. Add a subject first.")
        return

    print("\nSelect Subject:")
    for i, rec in enumerate(rows, 1):
        print(f"{i}. {rec['subject']} ({rec['attended']}/{rec['held']})")

    choice = input("Choice: ").strip()
    if not (choice.isdigit() and 1 <= int(choice) <= len(rows)):
        print("Invalid choice.")
        return
    rec = rows[int(choice) - 1]

    while True:
        ans = input("Present (P) or Absent (A): ").strip().lower()
        if ans in ("p", "present"):
            rec["held"] += 1
            rec["attended"] += 1
            break
        elif ans in ("a", "absent"):
            rec["held"] += 1
            break
        print("Invalid input. Enter Present (P) or Absent (A).")

    logic.save_records(records)
    print(f"Saved! {rec['name']} - {rec['subject']}: {rec['attended']}/{rec['held']}")


def view_shortage_report(records):
    report = logic.get_shortage_report(records)
    print(f"\n--- Shortage Report (Below {logic.MIN_PCT}%) ---")
    if not report:
        print("No students have attendance shortage.")
        return
    for rank, item in enumerate(report, 1):
        print(
            f"{rank}. {item['name']} ({item['id']}) | {item['subject']}: "
            f"{item['attended']}/{item['held']} ({item['pct']:.1f}%) - Need {item['extra']} classes"
        )


def admin_menu(records, admin_name):
    while True:
        print(f"\n=== Admin Menu ({admin_name}) ===")
        print("1. Add Student / Subject")
        print("2. Remove Subject")
        print("3. Mark Attendance")
        print("4. View Student Attendance")
        print("5. Class Shortage Report")
        print("6. Logout")
        choice = input("Choice (1-6): ").strip()

        if choice == "1":
            add_subject(records)
        elif choice == "2":
            remove_subject(records)
        elif choice == "3":
            mark_attendance(records)
        elif choice == "4":
            sid = input("Student ID: ").strip()
            rows = logic.get_student_records(records, sid)
            if rows:
                show_student_attendance(rows)
            else:
                print("Student not found.")
        elif choice == "5":
            view_shortage_report(records)
        elif choice == "6":
            print("Logged out.")
            break
        else:
            print("Invalid choice.")


def student_menu(records, student_id):
    rows = logic.get_student_records(records, student_id)
    name = rows[0]["name"]
    while True:
        print(f"\n=== Student Menu ({name}) ===")
        print("1. View My Attendance")
        print("2. Logout")
        choice = input("Choice (1-2): ").strip()

        if choice == "1":
            show_student_attendance(logic.get_student_records(records, student_id))
        elif choice == "2":
            print("Logged out.")
            break
        else:
            print("Invalid choice.")


def main():
    records = logic.load_records()
    print("=== Student Attendance & Shortage Predictor ===")

    while True:
        print("\n1. Login\n2. Exit")
        option = input("Choice: ").strip()

        if option == "2":
            print("Goodbye!")
            break
        if option != "1":
            print("Invalid choice.")
            continue

        user_id = input("User ID / Student ID: ").strip()

        if user_id in ADMINS:
            if input("Password: ").strip() == ADMINS[user_id]:
                admin_menu(records, user_id)
            else:
                print("Wrong password.")
        elif logic.get_student_records(records, user_id):
            student_menu(records, user_id)
        else:
            print("Student ID not found.")


main()
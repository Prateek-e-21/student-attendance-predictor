import csv

FILE_NAME = "subject_attendance.csv"
MIN_PCT = 75


def load_records():
    records = []
    try:
        with open(FILE_NAME, "r", newline="") as file:
            for row in csv.DictReader(file):
                records.append({
                    "id": row["id"],
                    "name": row["name"],
                    "subject": row["subject"],
                    "held": int(row["held"]),
                    "attended": int(row["attended"]),
                })
    except (FileNotFoundError, KeyError, ValueError):
        pass
    return records


def save_records(records):
    fields = ["id", "name", "subject", "held", "attended"]
    with open(FILE_NAME, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def find_record(records, student_id, subject):
    for rec in records:
        if rec["id"] == student_id and rec["subject"].lower() == subject.lower():
            return rec
    return None


def get_student_records(records, student_id):
    result = []
    for rec in records:
        if rec["id"] == student_id:
            result.append(rec)
    return result


def calculate_shortage(attended, held):
    if held == 0:
        return None, "No classes yet (record a class first)", 0

    pct = (attended / held) * 100
    if pct >= MIN_PCT:
        return pct, "OK (0 extra classes needed)", 0

    extra = 0
    while 100 * (attended + extra) < MIN_PCT * (held + extra):
        extra += 1
    return pct, f"Shortage! Need {extra} consecutive classes", extra


def get_pct(item):
    return item["pct"]


def get_shortage_report(records):
    report = []
    for rec in records:
        if rec["held"] > 0:
            pct, _, extra = calculate_shortage(rec["attended"], rec["held"])
            if pct < MIN_PCT:
                report.append({
                    "id": rec["id"],
                    "name": rec["name"],
                    "subject": rec["subject"],
                    "attended": rec["attended"],
                    "held": rec["held"],
                    "pct": pct,
                    "extra": extra,
                })
    report.sort(key=get_pct)
    return report
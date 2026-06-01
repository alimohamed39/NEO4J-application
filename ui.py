def header(title: str):
    print(f"\n=== {title.upper()} ===")

def success(msg: str):
    print(f"[SUCCESS] {msg}")

def error(msg: str):
    print(f"[ERROR] {msg}")

def info(msg: str):
    print(f"[INFO] {msg}")

def warn(msg: str):
    print(f"[WARNING] {msg}")

def ask(prompt: str, default: str = "") -> str:
    if default:
        res = input(f"{prompt} [{default}]: ").strip()
        return res if res else default
    return input(f"{prompt}: ").strip()

def ask_float(prompt: str) -> float:
    while True:
        try:
            return float(input(f"{prompt}: "))
        except ValueError:
            print("[ERROR] Please enter a valid number.")

def confirm(prompt: str) -> bool:
    res = input(f"{prompt} (y/n): ").strip().lower()
    return res in ['y', 'yes']

def lectures_table(rows: list[dict]):
    print(f"{'ID':<15} | {'Topic':<30} | {'ECTS':<5} | {'Professor(s)'}")
    print("-" * 75)
    for r in rows:
        profs = r.get("professors") or []
        prof_str = ", ".join(p for p in profs if p) or "N/A"
        print(f"{str(r.get('lectureId') or ''):<15} | {str(r.get('topic') or ''):<30} | {str(r.get('ects') or ''):<5} | {prof_str}")
    print()

def students_table(rows: list[dict]):
    print(f"{'#':<4} | {'Mat.Nr.':<10} | {'Name'}")
    print("-" * 40)
    for i, r in enumerate(rows, 1):
        print(f"{i:<4} | {str(r.get('matNr') or ''):<10} | {str(r.get('name') or '')}")
    print()

def exams_table(rows: list[dict]):
    print(f"{'#':<4} | {'Subject':<25} | {'Date':<12} | {'Room':<10} | {'Note':<15} | {'Current Grade'}")
    print("-" * 90)
    for i, r in enumerate(rows, 1):
        grade = r.get("existingGrade")
        g_str = str(grade) if grade is not None else "-"
        print(f"{i:<4} | {str(r.get('subject') or ''):<25} | {str(r.get('date') or ''):<12} | {str(r.get('room') or ''):<10} | {str(r.get('note') or ''):<15} | {g_str}")
    print()

def notifications_table(rows: list[dict]):
    print(f"{'Timestamp':<25} | {'Action':<8} | {'Type':<12} | {'Deleted ID':<15} | {'Deleted Name':<20} | {'Reason'}")
    print("-" * 110)
    for r in rows:
        print(f"{str(r.get('timestamp') or ''):<25} | {str(r.get('action') or ''):<8} | {str(r.get('nodeLabel') or ''):<12} | {str(r.get('deletedId') or ''):<15} | {str(r.get('deletedName') or ''):<20} | {str(r.get('reason') or '')}")
    print()

def pick_from_list(label: str, count: int) -> int | None:
    raw = ask(f"Enter # to select {label} (or 0 to cancel)", default="0")
    try:
        n = int(raw)
    except ValueError:
        print("[ERROR] Please enter a valid number.")
        return None
    if n == 0:
        return None
    if not (1 <= n <= count):
        print(f"[ERROR] Number must be between 1 and {count}.")
        return None
    return n - 1

def participants_table(rows: list[dict]):
    print(f"{'#':<4} | {'Mat.Nr.':<10} | {'Name'}")
    print("-" * 40)
    for i, r in enumerate(rows, 1):
        print(f"{i:<4} | {str(r.get('matNr') or ''):<10} | {str(r.get('name') or '')}")
    print()

def paths_table(rows: list[dict]):
    print(f"{'Length':<6} | {'Path'}")
    print("-" * 80)
    for r in rows:
        length = r.get("length")
        nodes = r.get("nodes") or []
        rels = r.get("rels") or []

        path_str = ""
        for i in range(len(nodes)):
            node = nodes[i]
            label = node.get("labels", [""])[0] if node.get("labels") else ""
            name = node.get("name", "")
            path_str += f"({label}: {name})"

            if i < len(rels):
                path_str += f" -[{rels[i]}]- "

        print(f"{str(length):<6} | {path_str}")
    print()

import os
import shutil
import mimetypes
from db import init_db, SessionLocal
from models import User, Profile, Location, Incident, Attachment, Comment
from tabulate import tabulate

ATTACH_DIR = "data/attachments"

def ensure_dirs():
    os.makedirs(ATTACH_DIR, exist_ok=True)

def list_users(session):
    users = session.query(User).all()
    rows = [(u.user_id, u.full_name, u.email, u.created_at.strftime("%Y-%m-%d")) for u in users]
    print(tabulate(rows, headers=["ID", "Full Name", "Email", "Created At"]))

def list_locations(session):
    locs = session.query(Location).all()
    rows = [(l.id, l.city, l.region, l.created_at.strftime("%Y-%m-%d")) for l in locs]
    print(tabulate(rows, headers=["ID", "City", "Region", "Created At"]))

def list_incidents(session):
    incidents = session.query(Incident).all()
    rows = []
    for inc in incidents:
        fullname = inc.user.full_name if inc.user else "N/A"
        city = inc.location.city if inc.location else "N/A"
        rows.append((inc.id, inc.type, fullname, city, inc.status or "N/A", inc.likes))
    print(tabulate(rows, headers=["ID", "Type", "Reporter", "City", "Status", "Likes"]))

def create_user(session):
    full_name = input("full name: ").strip()
    email = input("email: ").strip()
    password = input("password: ").strip()
    if session.query(User).filter_by(full_name=full_name).first():
        print("full_name already exists")
        return
    user = User(full_name=full_name, email=email, password=password)
    session.add(user)
    session.commit()
    print(f"User created: id={user.user_id}")

def create_profile(session):
    list_users(session)
    user_id = int(input("user_id: ").strip())
    username = input("profile username: ").strip()
    role = input("role (reporter/admin): ").strip() or "reporter"
    profile = Profile(username=username, role=role, user_id=user_id)
    session.add(profile)
    session.commit()
    print("Profile created.")

def create_location(session):
    city = input("city: ").strip()
    region = input("region: ").strip()
    loc = Location(city=city, region=region)
    session.add(loc)
    session.commit()
    print(f"Location created: id={loc.id}")

def create_incident(session):
    list_users(session)
    user_id = int(input("user_id (reporter): ").strip())
    list_locations(session)
    loc = input("location_id (blank allowed): ").strip()
    location_id = int(loc) if loc else None
    inc_type = input("type: ").strip()
    description = input("description: ").strip()
    inc = Incident(user_id=user_id, type=inc_type, location_id=location_id, description=description)
    session.add(inc)
    session.commit()
    print(f"Incident created id={inc.id}")

    attach_input = input("Attach files? (comma-separated paths, blank to skip): ").strip()
    if attach_input:
        paths = [p.strip() for p in attach_input.split(",") if p.strip()]
        for p in paths:
            if not os.path.exists(p):
                print(f"File not found: {p} — skipping")
                continue
            fname = os.path.basename(p)
            dest_name = f"incident_{inc.id}__{fname}"
            dest = os.path.join(ATTACH_DIR, dest_name)
            shutil.copy2(p, dest)
            mime, _ = mimetypes.guess_type(dest)
            att = Attachment(incident_id=inc.id, file_type=(mime or "application/octet-stream"), file_path=dest)
            session.add(att)
        session.commit()
        print("Attachments added.")

def create_comment(session):
    list_incidents(session)
    incident_id = int(input("incident_id: ").strip())
    title = input("comment title (anonymous): ").strip()
    c = Comment(title=title, incident_id=incident_id)
    session.add(c)
    session.commit()
    print("Comment created (anonymous).")

def show_incident_details(session):
    list_incidents(session)
    incident_id = int(input("incident_id to view: ").strip())
    inc = session.query(Incident).get(incident_id)
    if not inc:
        print("Not found")
        return
    print("\n=== INCIDENT DETAILS ===")
    print("ID:", inc.id)
    print("Type:", inc.type)
    print("Description:", inc.description)
    print("Reporter:", inc.user.full_name if inc.user else "N/A")
    print("Location:", inc.location.city if inc.location else "N/A")
    print("Status:", inc.status)
    print("Likes:", inc.likes)
    print("\nAttachments:")
    for a in inc.attachments:
        print(f"- ({a.id}) {a.file_path} [{a.file_type}] uploaded at {a.uploaded_at}")
    print("\nComments (anonymous):")
    for c in inc.comments:
        print(f"- ({c.id}) {c.title} at {c.created_at}")

def menu():
    init_db()
    ensure_dirs()
    session = SessionLocal()
    actions = [
        ("List users", lambda: list_users(session)),
        ("Create user", lambda: create_user(session)),
        ("Create profile", lambda: create_profile(session)),
        ("List locations", lambda: list_locations(session)),
        ("Create location", lambda: create_location(session)),
        ("List incidents", lambda: list_incidents(session)),
        ("Create incident (with attachments)", lambda: create_incident(session)),
        ("Create comment (anonymous)", lambda: create_comment(session)),
        ("Show incident details", lambda: show_incident_details(session)),
        ("Exit", None)
    ]
    try:
        while True:
            print("\n--- INCIDENT REPORTER CLI ---")
            for i, (name, _) in enumerate(actions, 1):
                print(f"{i}. {name}")
            choice = input("Choose: ").strip()
            if not choice.isdigit():
                print("Enter a number")
                continue
            choice = int(choice)
            if choice < 1 or choice > len(actions):
                print("Invalid")
                continue
            if actions[choice-1][0] == "Exit":
                break
            actions[choice-1][1]()
    finally:
        session.close()
        print("Goodbye!")

if __name__ == "__main__":
    menu()

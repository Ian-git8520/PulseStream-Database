from db import init_db, SessionLocal
from models import User, Profile, Location, Incident, Attachment, Comment
import os

DATA_DIR = "data/attachments"

SEED_USERS = [
    {"full_name": "Walter White", "email": "walter@example.com", "password": "12345"},
    {"full_name": "Mox Indigo", "email": "mox@example.com", "password": "pass123"},
    {"full_name": "Grace Hopper", "email": "grace@example.com", "password": "gracepw"},
]

SEED_PROFILES = [
    {"username": "walter", "role": "admin", "user_index": 0},
    {"username": "mox", "role": "reporter", "user_index": 1},
]

SEED_LOCATIONS = [
    {"city": "Nakuru", "region": "Eveready"},
    {"city": "Nairobi", "region": "CBD"},
]

SEED_INCIDENTS = [
    {"user_index": 0, "type": "Car Accident", "location_index": 0,
     "description": "A collision near Eveready Town.", "likes": 17},
    {"user_index": 1, "type": "Fire Outbreak", "location_index": 1,
     "description": "Fire in market stalls.", "likes": 43},
]

SEED_COMMENTS = [
    {"title": "pure carnage", "incident_index": 0},
    {"title": "Two casualties were reported", "incident_index": 0},
    {"title": "Emergency services responding", "incident_index": 1},
]

def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)

def seed():
    init_db()
    ensure_dirs()
    session = SessionLocal()
    try:
        users = []
        for u in SEED_USERS:
            user = User(full_name=u["full_name"], email=u["email"], password=u["password"])
            session.add(user)
            users.append(user)
        session.commit()

        for p in SEED_PROFILES:
            user = users[p["user_index"]]
            profile = Profile(username=p["username"], role=p["role"], user_id=user.user_id)
            session.add(profile)
        session.commit()

        locations = []
        for loc in SEED_LOCATIONS:
            l = Location(city=loc["city"], region=loc["region"])
            session.add(l)
            locations.append(l)
        session.commit()

        incidents = []
        for inc in SEED_INCIDENTS:
            user = users[inc["user_index"]]
            location = locations[inc["location_index"]]
            incident = Incident(user_id=user.user_id, type=inc["type"],
                                location_id=location.id, description=inc["description"],
                                likes=inc["likes"])
            session.add(incident)
            incidents.append(incident)
        session.commit()

        # create placeholder files for attachments
        for inc in incidents:
            for j in range(1, 3):
                fname = f"incident_{inc.id}_file{j}.txt"
                full = os.path.join(DATA_DIR, fname)
                with open(full, "w") as fh:
                    fh.write(f"Placeholder for incident {inc.id} file {j}\n")
                att = Attachment(incident_id=inc.id, file_type="text/plain", file_path=full)
                session.add(att)
        session.commit()

        # comments (anonymous per schema)
        for c in SEED_COMMENTS:
            comment = Comment(title=c["title"], incident_id=incidents[c["incident_index"]].id)
            session.add(comment)
        session.commit()

        print("Seed complete.")
    finally:
        session.close()

if __name__ == "__main__":
    seed()

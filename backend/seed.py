"""Seed sample HCP data for development."""

from app.database import SessionLocal, engine, Base
from app.models import HCP

SAMPLE_HCPS = [
    {"name": "Dr. Rajesh Sharma", "specialty": "Oncology", "institution": "Apollo Hospital", "email": "r.sharma@apollo.com"},
    {"name": "Dr. Priya Mehta", "specialty": "Cardiology", "institution": "Fortis Healthcare", "email": "p.mehta@fortis.com"},
    {"name": "Dr. Anil Kumar", "specialty": "Neurology", "institution": "Max Super Speciality", "email": "a.kumar@max.com"},
    {"name": "Dr. Sarah Johnson", "specialty": "Endocrinology", "institution": "Medanta Hospital", "email": "s.johnson@medanta.com"},
    {"name": "Dr. Michael Chen", "specialty": "Pulmonology", "institution": "AIIMS Delhi", "email": "m.chen@aiims.edu"},
    {"name": "Dr. Emily Davis", "specialty": "Rheumatology", "institution": "Columbia Asia", "email": "e.davis@columbia.com"},
    {"name": "Dr. James Wilson", "specialty": "Gastroenterology", "institution": "Manipal Hospital", "email": "j.wilson@manipal.com"},
    {"name": "Dr. Lisa Anderson", "specialty": "Dermatology", "institution": "Narayana Health", "email": "l.anderson@narayana.com"},
]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(HCP).count()
        if existing > 0:
            print(f"Database already has {existing} HCPs. Skipping seed.")
            return

        for hcp_data in SAMPLE_HCPS:
            db.add(HCP(**hcp_data))
        db.commit()
        print(f"Seeded {len(SAMPLE_HCPS)} HCPs successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()

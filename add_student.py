import requests
from datetime import datetime

# ✅ Supabase Configuration
SUPABASE_URL = "https://isevmtvdeogyinzrsywr.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlzZXZtdHZkZW9neWluenJzeXdyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTI5NDAyODcsImV4cCI6MjA2ODUxNjI4N30.J_YPrkRSukJVaLSvkzI4ARI-eEvdjzwDcGcOsX6Wrls"

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json"
}

# ✅ Student Data
data = [
    {
        "id": "22pa1a4268",
        "name": "bala sai",
        "branch": "Aiml",
        "starting_year": 2022,
        "total_attendance": 2,
        "standing": "G",
        "year": 4,
        "last_attendance_time": "2024-01-01T10:00:00"
    },
    {
        "id": "22pa1a4261",
        "name": "prudhvi",
        "branch": "it",
        "starting_year": 2022,
        "total_attendance": 2,
        "standing": "G",
        "year": 4,
        "last_attendance_time": "2024-01-01T11:31:00"

    },
    {
        "id": "22pa1a4274",
        "name": "mohith",
        "branch": "Aiml",
        "starting_year": 2022,
        "total_attendance": 0,
        "standing": "G",
        "year": 4,
        "last_attendance_time": "2024-01-01T14:31:00"

    }
]


def upsert_students():
    for student in data:
        student_id = student["id"]

        # Step 1: Fetch current record (if exists)
        get_url = f"{SUPABASE_URL}/rest/v1/students?id=eq.{student_id}&select=*"
        get_res = requests.get(get_url, headers=HEADERS)

        if get_res.status_code == 200:
            if not get_res.json():
                # Insert if not exists
                post_url = f"{SUPABASE_URL}/rest/v1/students"
                post_res = requests.post(post_url, headers=HEADERS, json=student)
                if post_res.status_code in [200, 201]:
                    print(f"✅ Inserted: {student_id}")
                else:
                    print(f"❌ Insert failed for {student_id}: {post_res.status_code} - {post_res.text}")
            else:
                # Exists → compare and update only if any field changed
                existing = get_res.json()[0]
                updates = {}

                for key in student:
                    if key in existing and student[key] != existing[key]:
                        updates[key] = student[key]

                if updates:
                    patch_url = f"{SUPABASE_URL}/rest/v1/students?id=eq.{student_id}"
                    patch_res = requests.patch(patch_url, headers=HEADERS, json=updates)
                    if patch_res.status_code == 204:
                        print(f"✅ Updated: {student_id} → {list(updates.keys())}")
                    else:
                        print(f"❌ Update failed for {student_id}: {patch_res.status_code} - {patch_res.text}")
                else:
                    print(f"🟡 No changes for {student_id}")
        else:
            print(f"❌ Failed to check {student_id}: {get_res.status_code} - {get_res.text}")


# 🔁 Run the upsert
upsert_students()

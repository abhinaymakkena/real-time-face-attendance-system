import os
import pickle
import cv2
import face_recognition
import requests

# ✅ Supabase config
SUPABASE_URL = "https://isevmtvdeogyinzrsywr.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlzZXZtdHZkZW9neWluenJzeXdyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTI5NDAyODcsImV4cCI6MjA2ODUxNjI4N30.J_YPrkRSukJVaLSvkzI4ARI-eEvdjzwDcGcOsX6Wrls"
BUCKET = "student-images"

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}"
}

FOLDER = "Images"
pathList = os.listdir(FOLDER)
print(f"🖼 Found {len(pathList)} image(s):", pathList)

# ✅ Load existing encodings if available
encoded_file = "encodedfile.p"
if os.path.exists(encoded_file):
    with open(encoded_file, "rb") as file:
        encodeListKnown, studentIds = pickle.load(file)
else:
    encodeListKnown = []
    studentIds = []

new_imgList = []
new_studentIds = []

for filename in pathList:
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        student_id = os.path.splitext(filename)[0]

        if student_id in studentIds:
            print(f"🔁 Skipping already-encoded student: {student_id}")
            continue

        img_path = os.path.join(FOLDER, filename)
        img = cv2.imread(img_path)
        resized_img = cv2.resize(img, (216, 216))
        cv2.imwrite(img_path, resized_img)

        new_imgList.append(resized_img)
        new_studentIds.append(student_id)

        # ✅ Check if image already exists in Supabase
        file_url = f"{SUPABASE_URL}/storage/v1/object/{BUCKET}/{student_id}.jpg"
        check = requests.get(file_url, headers=HEADERS)

        if check.status_code == 200:
            print(f"⚠️ Skipped upload: {student_id}.jpg already exists.")
            continue

        # ✅ Upload image
        with open(img_path, "rb") as f:
            upload = requests.post(file_url, headers={
                **HEADERS,
                "Content-Type": "image/jpeg"
            }, data=f.read())

        if upload.status_code in [200, 201]:
            print(f"✅ Uploaded {filename} to Supabase")
        else:
            print(f"❌ Failed to upload {filename}: {upload.text}")

# ✅ Function to encode faces
def findEncodings(imagesList):
    encodeList = []
    for img in imagesList:
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        faces = face_recognition.face_encodings(rgb)
        if faces:
            encodeList.append(faces[0])
        else:
            print("❌ No face found in image. Skipping...")
    return encodeList

# ✅ Encode only new images
print("🔍 Encoding new faces...")
newEncodings = findEncodings(new_imgList)
encodeListKnown.extend(newEncodings)
studentIds.extend(new_studentIds)

# ✅ Remove duplicates based on studentId
unique = {}
for idx, sid in enumerate(studentIds):
    if sid not in unique:
        unique[sid] = encodeListKnown[idx]

studentIds = list(unique.keys())
encodeListKnown = list(unique.values())

# ✅ Save encodings
with open(encoded_file, "wb") as file:
    pickle.dump([encodeListKnown, studentIds], file)

print(f"✅ Encoding Complete: {len(encodeListKnown)} face(s) encoded.")
print("📁 Saved encoded data to:", encoded_file)

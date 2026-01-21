import os
import pickle
import cv2
import numpy as np
import face_recognition
import cvzone
from datetime import datetime
from supabase import create_client, Client

# Supabase credentials
SUPABASE_URL = "https://isevmtvdeogyinzrsywr.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlzZXZtdHZkZW9neWluenJzeXdyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTI5NDAyODcsImV4cCI6MjA2ODUxNjI4N30.J_YPrkRSukJVaLSvkzI4ARI-eEvdjzwDcGcOsX6Wrls"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Webcam setup
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

# Load background and mode images
imgBackground = cv2.imread("resources/background.png")
modePathList = sorted(os.listdir("resources/Modes"), key=lambda x: int(x.split('.')[0]))
imgModeList = [cv2.imread(os.path.join("resources/Modes", path)) for path in modePathList]

# Load encoded face data
with open("encodedfile.p", "rb") as file:
    encodeListKnown, studentIds = pickle.load(file)

# Initial variables
modeType = 1
counter = 0
id = -1
imgStudent = None
studentInfo = {}
image_cache = {}
loadingData = False
showLoadingInBox = False

# Supabase helper functions
def fetch_student_info(student_id):
    try:
        res = supabase.table("students").select("*").eq("id", student_id).single().execute()
        return res.data
    except Exception as e:
        print("Error fetching student info:", e)
        return None

def fetch_student_image(student_id):
    try:
        img_bytes = supabase.storage.from_('student-images').download(f"{student_id}.jpg")
        arr = np.asarray(bytearray(img_bytes), dtype=np.uint8)
        return cv2.imdecode(arr, cv2.IMREAD_COLOR)
    except Exception as e:
        print("Error fetching student image:", e)
        return None

def update_attendance(student_id, total_attendance):
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        supabase.table("students").update({
            "total_attendance": total_attendance,
            "last_attendance_time": now
        }).eq("id", student_id).execute()
    except Exception as e:
        print("Error updating attendance:", e)

# Main loop
while True:
    success, img = cap.read()
    imgS = cv2.resize(img, (0, 0), fx=0.25, fy=0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

    faceCurFrame = face_recognition.face_locations(imgS)
    encodeCurFrame = face_recognition.face_encodings(imgS, faceCurFrame)

    imgBackground[162:162 + 480, 55:55 + 640] = img
    imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType - 1]

    if faceCurFrame:
        for encodeFace, faceLoc in zip(encodeCurFrame, faceCurFrame):
            matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
            faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
            matchIndex = np.argmin(faceDis)

            if matches[matchIndex]:
                id = studentIds[matchIndex]
                y1, x2, y2, x1 = [v * 4 for v in faceLoc]
                bbox = 55 + x1, 162 + y1, x2 - x1, y2 - y1
                imgBackground = cvzone.cornerRect(imgBackground, bbox, rt=0)

                if counter == 0:
                    loadingData = True
                    showLoadingInBox = True
                    modeType = 2  # switch to mode 2 when fetching begins
                    studentInfo = fetch_student_info(id)
                    if studentInfo:
                        if id not in image_cache:
                            face_img = fetch_student_image(id)
                            if face_img is not None:
                                face_img = cv2.resize(face_img, (216, 216))
                                image_cache[id] = face_img
                        imgStudent = image_cache.get(id)
                        loadingData = False
                        showLoadingInBox = False
                        counter = 1

        if counter != 0:
            if modeType == 2:
                if loadingData and showLoadingInBox:
                    cv2.putText(imgBackground, "Loading", (275, 400),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 4)
                else:
                    if counter <= 10:
                        cv2.putText(imgBackground, str(studentInfo['total_attendance']), (861, 125),
                                    cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 1)
                        cv2.putText(imgBackground, str(studentInfo['branch']), (1006, 550),
                                    cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1)
                        cv2.putText(imgBackground, str(id), (1006, 493),
                                    cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1)
                        cv2.putText(imgBackground, str(studentInfo['standing']), (910, 625),
                                    cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1)
                        cv2.putText(imgBackground, str(studentInfo['year']), (1025, 625),
                                    cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1)
                        cv2.putText(imgBackground, str(studentInfo['starting_year']), (1125, 625),
                                    cv2.FONT_HERSHEY_COMPLEX, 0.6, (100, 100, 100), 1)
                        (w, h), _ = cv2.getTextSize(studentInfo['name'], cv2.FONT_HERSHEY_COMPLEX, 1, 1)
                        offset = (414 - w) // 2
                        cv2.putText(imgBackground, str(studentInfo['name']), (808 + offset, 445),
                                    cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 50), 1)
                        if imgStudent is not None:
                            imgBackground[175:175 + 216, 909:909 + 216] = imgStudent

                if counter == 10:
                    now = datetime.now()
                    last_time_str = studentInfo.get('last_attendance_time', '')
                    try:
                        last_time = datetime.fromisoformat(last_time_str).replace(microsecond=0)
                    except:
                        last_time = now
                    secondsElapsed = (now - last_time).total_seconds()

                    if secondsElapsed > 30:
                        studentInfo['total_attendance'] += 1
                        update_attendance(id, studentInfo['total_attendance'])
                        modeType = 3
                    else:
                        modeType = 4

                counter += 1

            elif modeType in [3, 4]:
                imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType - 1]
                counter += 1
                if counter >= 20:
                    modeType = 1
                    counter = 0
                    studentInfo = {}
                    imgStudent = None
                    showLoadingInBox = False
    else:
        modeType = 1
        counter = 0
        showLoadingInBox = True

    cv2.imshow("Face Attendance", imgBackground)
    cv2.waitKey(1)

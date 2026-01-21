import pickle

# Load existing encodings
with open("encodedfile.p", "rb") as file:
    encodeListKnown, studentIds = pickle.load(file)

# Deduplicate
unique_ids = {}
for i, student_id in enumerate(studentIds):
    if student_id not in unique_ids:
        unique_ids[student_id] = encodeListKnown[i]

# Extract cleaned lists
cleaned_ids = list(unique_ids.keys())
cleaned_encodings = list(unique_ids.values())

# Save cleaned encodings
with open("encodedfile.p", "wb") as file:
    pickle.dump([cleaned_encodings, cleaned_ids], file)

print(f"✅ Cleaned: {len(studentIds) - len(cleaned_ids)} duplicates removed.")
print(f"🧑‍🎓 Final student count: {len(cleaned_ids)}")

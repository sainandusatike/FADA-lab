import csv
import json
import requests

API_URL = "https://jsonplaceholder.typicode.com/users"
INPUT_CSV = "students.csv"
FALLBACK_JSON = "supplementary_data.json"
OUTPUT_JSON = "combined_student_records.json"


def read_students_csv(filepath):
    """Read student records from a CSV file into a list of dictionaries."""
    students = []
    with open(filepath, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            students.append({
                "roll_no": row["roll_no"],
                "name": row["name"],
                "section": row["section"],
                "marks": {
                    "python": int(row["python"]),
                    "dbms": int(row["dbms"]),
                    "ai_ml": int(row["ai_ml"]),
                    "data_analytics": int(row["data_analytics"]),
                },
            })
    return students


def compute_grade(percentage):
    """Assign a letter grade based on percentage."""
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    return "F"


def calculate_totals_and_grades(students):
    """Compute total marks, percentage, and grade for each student."""
    for student in students:
        marks_list = list(student["marks"].values())
        total = sum(marks_list)
        percentage = round(total / len(marks_list), 2)
        student["total"] = total
        student["percentage"] = percentage
        student["grade"] = compute_grade(percentage)
    return students


def fetch_supplementary_data(url, fallback_file):
    """Fetch supplementary user data from a public REST API with JSON fallback."""
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        print(f"Fetched supplementary data from API: {url}")
        return response.json(), "REST_API"
    except requests.RequestException:
        print(f"API unavailable; loading sample JSON from {fallback_file}")
        with open(fallback_file, mode="r", encoding="utf-8") as file:
            return json.load(file), "LOCAL_SAMPLE_JSON"


def combine_records(students, api_data, source):
    """Merge student academic records with parsed supplementary API data."""
    combined = []
    for idx, student in enumerate(students):
        mentor = api_data[idx % len(api_data)]
        record = dict(student)
        record["mentor"] = {
            "name": mentor.get("name"),
            "email": mentor.get("email"),
            "organization": mentor.get("company", {}).get("name"),
            "city": mentor.get("address", {}).get("city"),
        }
        combined.append(record)
    return {
        "data_source": source,
        "total_students": len(combined),
        "records": combined,
    }


def main():
    students = read_students_csv(INPUT_CSV)
    students = calculate_totals_and_grades(students)
    api_data, source = fetch_supplementary_data(API_URL, FALLBACK_JSON)
    combined = combine_records(students, api_data, source)

    with open(OUTPUT_JSON, mode="w", encoding="utf-8") as out_file:
        json.dump(combined, out_file, indent=4)

    print(f"\nProcessed {combined['total_students']} student records.")
    print(f"Saved combined output to: {OUTPUT_JSON}\n")
    print(f"{'Roll No':<12} {'Name':<16} {'Total':<7} {'%':<8} {'Grade':<6} {'Mentor'}")
    print("-" * 74)
    for rec in combined["records"]:
        print(
            f"{rec['roll_no']:<12} {rec['name']:<16} {rec['total']:<7} "
            f"{rec['percentage']:<8.2f} {rec['grade']:<6} {rec['mentor']['name']}"
        )


if __name__ == "__main__":
    main()

"""
TechEdu University - Dummy Data Generator
Generates realistic data for 15,000 students across 8 campuses
"""

import pymysql
import random
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

# Database connection
conn = pymysql.connect(
    host=os.getenv("MYSQL_HOST", "localhost"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    user=os.getenv("MYSQL_USER", "root"),
    password=os.getenv("MYSQL_PASSWORD", ""),
    database=os.getenv("MYSQL_DATABASE", "uniassist")
)
cursor = conn.cursor()

# TechEdu University Data
CAMPUSES = ["Main Campus", "North Campus", "South Campus", "East Campus", 
            "West Campus", "Downtown Campus", "Medical Campus", "Engineering Campus"]

PROGRAMS = [
    "Computer Science", "Engineering", "Business Administration", "Biology",
    "Psychology", "Mathematics", "English Literature", "Chemistry",
    "Physics", "Economics", "Political Science", "Nursing",
    "Education", "Art & Design", "Music", "History"
]

FIRST_NAMES = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
    "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
    "Thomas", "Sarah", "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Lisa",
    "Matthew", "Betty", "Anthony", "Margaret", "Mark", "Sandra", "Donald", "Ashley",
    "Steven", "Kimberly", "Paul", "Emily", "Andrew", "Donna", "Joshua", "Michelle"
]

LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
    "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
    "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Thompson", "White",
    "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young"
]

COURSES = [
    ("CS101", "Introduction to Programming", 3),
    ("CS201", "Data Structures", 4),
    ("CS301", "Algorithms", 4),
    ("CS401", "Software Engineering", 3),
    ("MATH101", "Calculus I", 4),
    ("MATH201", "Calculus II", 4),
    ("MATH301", "Linear Algebra", 3),
    ("ENG101", "English Composition", 3),
    ("ENG201", "Literature", 3),
    ("BUS101", "Business Fundamentals", 3),
    ("BUS201", "Marketing", 3),
    ("BUS301", "Finance", 3),
    ("BIO101", "General Biology", 4),
    ("BIO201", "Genetics", 4),
    ("CHEM101", "General Chemistry", 4),
    ("PHYS101", "Physics I", 4),
    ("PSY101", "Introduction to Psychology", 3),
    ("HIST101", "World History", 3),
    ("ECON101", "Microeconomics", 3),
    ("ECON201", "Macroeconomics", 3)
]

BUILDINGS = [
    "North Hall", "South Hall", "East Hall", "West Hall",
    "Tower A", "Tower B", "Tower C", "Riverside Dorm",
    "Lakeside Dorm", "Mountain View", "Campus Suites", "University Plaza"
]

GRADES = ["A", "A-", "B+", "B", "B-", "C+", "C", "C-"]

print("🎓 TechEdu University Data Generator")
print("=" * 60)

# 1. Insert Courses
print("\n📚 Inserting courses...")
for code, name, credits in COURSES:
    try:
        cursor.execute("""
            INSERT INTO courses (code, name, credits) 
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE name=name
        """, (code, name, credits))
    except:
        pass
conn.commit()
print(f"✓ Inserted {len(COURSES)} courses")

# 2. Generate Students
print("\n👥 Generating 15,000 students...")
students_data = []
for i in range(1, 15001):
    student_id = f"STU{2024000 + i}"
    name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
    email = f"{name.lower().replace(' ', '.')}@techedu.edu"
    program = random.choice(PROGRAMS)
    year = random.randint(1, 4)
    gpa = round(random.uniform(2.0, 4.0), 2)
    
    students_data.append((student_id, name, email, program, year, gpa))
    
    if i % 1000 == 0:
        print(f"  Generated {i} students...")

print("💾 Inserting students into database...")
batch_size = 1000
for i in range(0, len(students_data), batch_size):
    batch = students_data[i:i+batch_size]
    cursor.executemany("""
        INSERT INTO students (id, name, email, program, year, gpa)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE name=name
    """, batch)
    conn.commit()
    print(f"  Inserted {min(i+batch_size, len(students_data))} students...")

print(f"✓ Inserted {len(students_data)} students")

# 3. Generate Financial Aid
print("\n💰 Generating financial aid records...")
cursor.execute("SELECT id FROM students")
student_ids = [row[0] for row in cursor.fetchall()]

financial_aid_data = []
for student_id in student_ids[:12000]:  # 80% get financial aid
    status = random.choice(["Active", "Pending", "Disbursed"])
    amount = random.choice([5000, 8000, 10000, 12000, 15000, 18000, 20000])
    disbursement_date = (datetime.now() + timedelta(days=random.randint(1, 90))).date()
    financial_aid_data.append((student_id, status, amount, disbursement_date))

print("💾 Inserting financial aid records...")
for i in range(0, len(financial_aid_data), batch_size):
    batch = financial_aid_data[i:i+batch_size]
    cursor.executemany("""
        INSERT INTO financial_aid (student_id, status, amount, disbursement_date)
        VALUES (%s, %s, %s, %s)
    """, batch)
    conn.commit()
    print(f"  Inserted {min(i+batch_size, len(financial_aid_data))} records...")

print(f"✓ Inserted {len(financial_aid_data)} financial aid records")

# 4. Generate Enrollments
print("\n📖 Generating course enrollments...")
cursor.execute("SELECT id FROM courses")
course_ids = [row[0] for row in cursor.fetchall()]

enrollments_data = []
for student_id in student_ids:
    # Each student enrolled in 3-6 courses
    num_courses = random.randint(3, 6)
    student_courses = random.sample(course_ids, num_courses)
    
    for course_id in student_courses:
        grade = random.choice(GRADES) if random.random() > 0.3 else None
        semester = random.choice(["Fall 2024", "Spring 2024", "Fall 2023"])
        enrollments_data.append((student_id, course_id, grade, semester))

print("💾 Inserting enrollments...")
for i in range(0, len(enrollments_data), batch_size):
    batch = enrollments_data[i:i+batch_size]
    cursor.executemany("""
        INSERT INTO enrollments (student_id, course_id, grade, semester)
        VALUES (%s, %s, %s, %s)
    """, batch)
    conn.commit()
    print(f"  Inserted {min(i+batch_size, len(enrollments_data))} enrollments...")

print(f"✓ Inserted {len(enrollments_data)} enrollments")

# 5. Generate Housing
print("\n🏠 Generating housing assignments...")
housing_data = []
for student_id in student_ids[:10000]:  # 67% live on campus
    building = random.choice(BUILDINGS)
    room = f"{random.randint(1, 5)}{random.randint(0, 9)}{random.choice(['A', 'B', 'C', 'D'])}"
    move_in_date = (datetime.now() - timedelta(days=random.randint(30, 365))).date()
    housing_data.append((student_id, building, room, move_in_date))

print("💾 Inserting housing records...")
for i in range(0, len(housing_data), batch_size):
    batch = housing_data[i:i+batch_size]
    cursor.executemany("""
        INSERT INTO housing (student_id, building, room, move_in_date)
        VALUES (%s, %s, %s, %s)
    """, batch)
    conn.commit()
    print(f"  Inserted {min(i+batch_size, len(housing_data))} records...")

print(f"✓ Inserted {len(housing_data)} housing records")

# Summary
print("\n" + "=" * 60)
print("✅ DATA GENERATION COMPLETE!")
print("=" * 60)
print(f"📊 Summary:")
print(f"  • Students: {len(students_data)}")
print(f"  • Courses: {len(COURSES)}")
print(f"  • Financial Aid: {len(financial_aid_data)}")
print(f"  • Enrollments: {len(enrollments_data)}")
print(f"  • Housing: {len(housing_data)}")
print(f"  • Campuses: {len(CAMPUSES)}")
print(f"  • Programs: {len(PROGRAMS)}")
print("\n🎉 TechEdu University database is ready!")

cursor.close()
conn.close()

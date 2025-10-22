
import json
import random
from datetime import datetime, timedelta

def generate_internship_data(num_documents=20):
    education_levels = ["High School", "Bachelors", "Masters", "PhD"]
    skill_combinations = {
        "IT": ["Python", "Java", "C++", "JavaScript", "MongoDB", "SQL", "Data Structures", "Algorithms", "Cloud Computing"],
        "Marketing": ["Digital Marketing", "SEO", "Content Creation", "Social Media Management", "Analytics", "Communication"],
        "Research": ["Statistical Analysis", "Machine Learning", "Deep Learning", "Data Science", "Academic Writing", "Experiment Design"],
        "HR": ["Recruitment", "Onboarding", "Employee Relations", "HRIS", "Compensation & Benefits"],
        "Finance": ["Financial Modeling", "Investment Analysis", "Accounting", "Excel", "Data Analysis"],
        "Product Management": ["Product Lifecycle", "Market Research", "Agile", "Scrum", "UI/UX Principles", "Roadmapping"],
        "Operations": ["Supply Chain Management", "Logistics", "Process Improvement", "Project Management"]
    }
    locations = ["Bangalore", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"]
    categories = ["IT", "Marketing", "Research", "HR", "Finance", "Product Management", "Operations"]
    stipend_ranges = {
        "High School": (5000, 10000),
        "Bachelors": (10000, 25000),
        "Masters": (20000, 40000),
        "PhD": (30000, 60000)
    }
    durations = [1, 2, 3, 4, 5, 6] # months

    internships = []

    for i in range(num_documents):
        category = random.choice(categories)
        education = random.choice(education_levels)
        location = random.choice(locations)

        stipend_min, stipend_max = stipend_ranges[education]
        stipend = random.randrange(stipend_min, stipend_max, 1000) # increments of 1000

        duration = random.choice(durations)
        start_date = (datetime.now() + timedelta(days=random.randint(0, 90))).strftime("%Y-%m-%d")
        end_date = (datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=30 * duration)).strftime("%Y-%m-%d")

        skills = random.sample(skill_combinations[category], k=min(random.randint(3, 6), len(skill_combinations[category])))

        internship = {
            "title": f"{category} PM Intern",
            "company": "MongoDB",
            "location": location,
            "category": category,
            "education_level_required": education,
            "skills_required": skills,
            "stipend_per_month": stipend,
            "duration_months": duration,
            "start_date": start_date,
            "end_date": end_date,
            "description": f"This is a {duration}-month {category} PM Internship at MongoDB located in {location}. We are looking for candidates with a {education} degree and strong skills in {', '.join(skills)}.",
            "posted_date": datetime.now().strftime("%Y-%m-%d")
        }
        internships.append(internship)
    
    return internships

def generate_dropdown_options():
    return {
        "education_levels": ["High School", "Bachelors", "Masters", "PhD"],
        "categories": ["IT", "Marketing", "Research", "HR", "Finance", "Product Management", "Operations"],
        "locations": ["Bangalore", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"],
        "stipend_per_month_min": 5000,
        "stipend_per_month_max": 60000,
        "duration_months_min": 1,
        "duration_months_max": 6
    }

if __name__ == "__main__":
    # Generate internship documents
    internship_documents = generate_internship_data(20)
    with open("mongodb_internships.json", "w") as f:
        json.dump(internship_documents, f, indent=4)
    print("Generated 20 sample MongoDB internship documents in mongodb_internships.json")

    # Generate dropdown options document
    dropdown_options = generate_dropdown_options()
    with open("dropdown_options.json", "w") as f:
        json.dump(dropdown_options, f, indent=4)
    print("Generated dropdown options in dropdown_options.json")

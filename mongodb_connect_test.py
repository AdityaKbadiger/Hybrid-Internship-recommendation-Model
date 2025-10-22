
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
from urllib.parse import quote_plus

# Replace with your MongoDB Atlas connection string
# You can find this in your MongoDB Atlas dashboard under 'Database Access' -> 'Connect'
# If your password contains special characters like '@', '#', '!', etc., you need to URL-encode it.
# Example: if password is 'Adiatl@02', it should be 'Adiatl%4002'

username = "AdityaKbadiger"
password = "Adiatl@02" # Your actual password here
encoded_password = quote_plus(password)

MONGO_URI = f"mongodb+srv://{username}:{encoded_password}@cluster0.bjgev05.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

def connect_to_mongodb():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000) # 5 second timeout
        # The ismaster command is cheap and does not require auth.                                                                                                
        client.admin.command('ismaster')
        print("Successfully connected to MongoDB Atlas!")
        return client
    except ServerSelectionTimeoutError as err:
        print(f"Could not connect to MongoDB Atlas: {err}")
        print("Please check your connection string, network access (IP Whitelisting), and firewall.")
        return None

def insert_sample_data(client):
    if client is None:
        return

    db = client.internship_db # Replace with your database name
    collection = db.internships # Replace with your collection name

    sample_internship = {
        "title": "Sample PM Intern",
        "company": "MongoDB",
        "location": "Bangalore",
        "category": "Product Management",
        "education_level_required": "Bachelors",
        "skills_required": ["Agile", "Scrum", "Market Research"],
        "stipend_per_month": 20000,
        "duration_months": 3
    }

    try:
        result = collection.insert_one(sample_internship)
        print(f"Inserted sample internship with ID: {result.inserted_id}")
    except Exception as e:
        print(f"Error inserting data: {e}")

if __name__ == "__main__":
    mongo_client = connect_to_mongodb()
    if mongo_client:
        insert_sample_data(mongo_client)
        mongo_client.close() # Close the connection when done

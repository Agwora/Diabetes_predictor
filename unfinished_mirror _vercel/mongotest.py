import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure

# Try to load local .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

mongo_uri ="mongodb+srv://brayo2884:brayo28842025@cluster0.tgbhpoi.mongodb.net/?appName=Cluster0"

if not mongo_uri:
    print("❌ ERROR: MONGO_URI environment variable is missing!")
    exit(1)

print("Connecting to MongoDB Atlas...")
try:
    # Set a 5-second timeout so it doesn't hang forever if blocked
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    
    # The ping command triggers an actual network call to test the connection
    client.admin.command('ping')
    print("✅ SUCCESS: Successfully connected to MongoDB Atlas!")
    
except ConnectionFailure:
    print("❌ ERROR: Could not connect to the server. Check your Network Access (IP Whitelist) in Atlas.")
except OperationFailure:
    print("❌ ERROR: Authentication failed. Your database username or password is incorrect.")
except Exception as e:
    print(f"❌ ERROR: Something else went wrong: {e}")

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

print("Python path:", sys.executable)
print("Working directory:", os.getcwd())
print()

print("Test 1: Load .env file")
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("OK: .env file loaded")
    print("  JWT_SECRET:", os.getenv("JWT_SECRET", "not set")[:20], "...")
    print("  DATABASE_URL:", os.getenv("DATABASE_URL", "not set"))
except Exception as e:
    print(f"ERROR: {e}")

print()
print("Test 2: Import database module")
try:
    from infrastructure.database import db_instance, init_database
    print("OK: Database module imported")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("Test 3: Initialize database")
try:
    init_database()
    print("OK: Database initialized")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("Test 4: Test ConversationManager")
try:
    from utils.conversation import ConversationManager
    cm = ConversationManager()
    print("OK: ConversationManager created")
    
    conv_id = cm.create("1")
    print(f"OK: Conversation created: {conv_id}")
    
    conv = cm.get_conversation(conv_id)
    print(f"OK: Conversation retrieved: {conv}")
    
    cm.delete(conv_id)
    print(f"OK: Conversation deleted")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()

print()
print("Test 5: Import main app")
try:
    from main import app
    print("OK: FastAPI app imported")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()

print()
print("All tests done!")

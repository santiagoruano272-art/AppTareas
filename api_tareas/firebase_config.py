import os
import firebase_admin
from firebase_admin import credentials, firestore
from dotenv import load_dotenv

load_dotenv()

def getFirestore_client():
    if not firebase_admin._apps:
        basedir = os.path.dirname(os.path.dirname(__file__))
        file_name = os.getenv('ACCOUNT_KEYS')
        cert_path = os.path.join(basedir, file_name)
        cred = credentials.Certificate(cert_path)
        firebase_admin.initialize_app(cred) 
    return firestore.client()
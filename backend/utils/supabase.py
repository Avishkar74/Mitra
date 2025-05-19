import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Load environment variables
load_dotenv()

class SupabaseService:
    """Service for interacting with Supabase"""
    
    def __init__(self):
        """Initialize Supabase client"""
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_KEY")
        
        if not self.supabase_url or not self.supabase_key:
            raise ValueError("SUPABASE_URL or SUPABASE_KEY environment variables are not set")
        
        self.client: Client = create_client(self.supabase_url, self.supabase_key)
    
    def get_questions(self):
        """Get all questions from the database"""
        response = self.client.table("questions").select("*").execute()
        return response.data
    
    def get_question(self, question_id):
        """Get a specific question by ID"""
        response = self.client.table("questions").select("*").eq("id", question_id).execute()
        return response.data[0] if response.data else None
    
    def get_questions_by_difficulty(self, difficulty):
        """Get questions filtered by difficulty"""
        response = self.client.table("questions").select("*").eq("difficulty", difficulty).execute()
        return response.data
    
    def search_questions(self, query):
        """Search questions by title and description"""
        response = self.client.table("questions").select("*").or_(
            f"title.ilike.%{query}%,description.ilike.%{query}%"
        ).execute()
        return response.data
    
    def create_question(self, question_data):
        """Create a new question"""
        response = self.client.table("questions").insert(question_data).execute()
        return response.data[0] if response.data else None

# Create a singleton instance
supabase = SupabaseService()
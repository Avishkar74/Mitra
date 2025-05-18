from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from models.question import Question, QuestionCreate
from models.response import StandardResponse

router = APIRouter()

# Mock data for development
mock_questions = [
    {
        "id": 1,
        "title": "Two Sum",
        "description": "Given an array of integers nums and an integer target...",
        "difficulty": "easy",
        "category": "arrays",
        "constraints": ["2 <= nums.length <= 10^4"],
        "examples": [
            {
                "input": "nums = [2,7,11,15], target = 9",
                "output": "[0,1]",
                "explanation": "Because nums[0] + nums[1] == 9, we return [0, 1]."
            }
        ],
        "testCases": [
            {
                "input": "[2,7,11,15], 9",
                "output": "[0,1]"
            }
        ],
        "solution_templates": {
            "java": "class Solution { ... }",
            "python": "def twoSum(nums, target): ...",
            "javascript": "function twoSum(nums, target) { ... }",
            "cpp": "vector<int> twoSum(vector<int>& nums, int target) { ... }"
        }
    }
    # Add more mock questions as needed
]

@router.get("/", response_model=StandardResponse[List[Question]])
async def get_all_questions(
    difficulty: Optional[str] = Query(None, description="Filter by difficulty (easy, medium, hard)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search in title and description")
):
    """
    Get all questions with optional filtering
    """
    questions = mock_questions.copy()
    
    # Apply filters if provided
    if difficulty:
        questions = [q for q in questions if q["difficulty"] == difficulty]
    
    if category:
        questions = [q for q in questions if q["category"] == category]
    
    if search:
        search_lower = search.lower()
        questions = [q for q in questions if search_lower in q["title"].lower() or search_lower in q["description"].lower()]
    
    return StandardResponse(
        data=questions,
        message="Questions retrieved successfully",
        success=True
    )

@router.get("/{question_id}", response_model=StandardResponse[Question])
async def get_question(question_id: int):
    """
    Get a specific question by ID
    """
    for question in mock_questions:
        if question["id"] == question_id:
            return StandardResponse(
                data=question,
                message="Question retrieved successfully",
                success=True
            )
    
    raise HTTPException(status_code=404, detail="Question not found")

@router.post("/", response_model=StandardResponse[Question])
async def create_question(question: QuestionCreate):
    """
    Create a new question (for admin purposes)
    """
    # Logic to create a new question in the database
    # For now, we'll just return the created question with a mock ID
    new_question = question.model_dump()
    new_question["id"] = len(mock_questions) + 1
    
    return StandardResponse(
        data=new_question,
        message="Question created successfully",
        success=True
    )

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from models.question import CodingQuestion, QuestionDifficulty
from typing import Dict, Any
import logging
import json
import os
from pathlib import Path

# Configure logger
logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# In-memory storage for questions (will be replaced with database later)
questions_data_file = Path(__file__).parent.parent.parent / "data" / "questions.json"
questions: List[CodingQuestion] = []

# Create the data directory if it doesn't exist
os.makedirs(os.path.dirname(questions_data_file), exist_ok=True)

# Load questions from file or initialize with sample data
try:
    if os.path.exists(questions_data_file):
        with open(questions_data_file, "r") as f:
            questions_raw = json.load(f)
            questions = [CodingQuestion(**q) for q in questions_raw]
    else:
        # Sample questions data
        sample_questions = [
            {
                "id": 1,
                "title": "Two Sum",
                "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
                "difficulty": "easy",
                "category": "arrays",
                "examples": [
                    {
                        "input": "nums = [2,7,11,15], target = 9",
                        "output": "[0,1]",
                        "explanation": "Because nums[0] + nums[1] == 9, we return [0, 1]."
                    }
                ],
                "constraints": [
                    "2 <= nums.length <= 104",
                    "-109 <= nums[i] <= 109",
                    "-109 <= target <= 109",
                    "Only one valid answer exists."
                ],
                "test_cases": [
                    {"input": {"nums": [2, 7, 11, 15], "target": 9}, "output": [0, 1]},
                    {"input": {"nums": [3, 2, 4], "target": 6}, "output": [1, 2]},
                    {"input": {"nums": [3, 3], "target": 6}, "output": [0, 1]}
                ]
            },
            {
                "id": 2,
                "title": "Reverse String",
                "description": "Write a function that reverses a string. The input string is given as an array of characters s.",
                "difficulty": "easy",
                "category": "strings",
                "examples": [
                    {
                        "input": "s = [\"h\",\"e\",\"l\",\"l\",\"o\"]",
                        "output": "[\"o\",\"l\",\"l\",\"e\",\"h\"]",
                        "explanation": "Reverse the string in-place."
                    }
                ],
                "constraints": [
                    "1 <= s.length <= 105",
                    "s[i] is a printable ascii character."
                ],
                "test_cases": [
                    {"input": {"s": ["h", "e", "l", "l", "o"]}, "output": ["o", "l", "l", "e", "h"]},
                    {"input": {"s": ["H", "a", "n", "n", "a", "h"]}, "output": ["h", "a", "n", "n", "a", "H"]}
                ]
            },
            {
                "id": 3,
                "title": "Maximum Subarray",
                "description": "Find the contiguous subarray (containing at least one number) which has the largest sum and return its sum.",
                "difficulty": "medium",
                "category": "dynamic programming",
                "examples": [
                    {
                        "input": "nums = [-2,1,-3,4,-1,2,1,-5,4]",
                        "output": "6",
                        "explanation": "The subarray [4,-1,2,1] has the largest sum 6."
                    }
                ],
                "constraints": [
                    "1 <= nums.length <= 105",
                    "-104 <= nums[i] <= 104"
                ],
                "test_cases": [
                    {"input": {"nums": [-2, 1, -3, 4, -1, 2, 1, -5, 4]}, "output": 6},
                    {"input": {"nums": [1]}, "output": 1},
                    {"input": {"nums": [5, 4, -1, 7, 8]}, "output": 23}
                ]
            },
            {
                "id": 4,
                "title": "Valid Parentheses",
                "description": "Given a string s containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.",
                "difficulty": "easy",
                "category": "stacks",
                "examples": [
                    {
                        "input": "s = \"()\"",
                        "output": "true",
                        "explanation": "The brackets are matched and in the correct order."
                    }
                ],
                "constraints": [
                    "1 <= s.length <= 104",
                    "s consists of parentheses only '()[]{}'."
                ],
                "test_cases": [
                    {"input": {"s": "()"}, "output": True},
                    {"input": {"s": "()[]{}"}, "output": True},
                    {"input": {"s": "(]"}, "output": False},
                    {"input": {"s": "([)]"}, "output": False},
                    {"input": {"s": "{[]}"}, "output": True}
                ]
            },
            {
                "id": 5,
                "title": "Merge Two Sorted Lists",
                "description": "Merge two sorted linked lists and return it as a sorted list.",
                "difficulty": "easy",
                "category": "linked lists",
                "examples": [
                    {
                        "input": "l1 = [1,2,4], l2 = [1,3,4]",
                        "output": "[1,1,2,3,4,4]",
                        "explanation": "Merge the two lists in ascending order."
                    }
                ],
                "constraints": [
                    "The number of nodes in both lists is in the range [0, 50].",
                    "-100 <= Node.val <= 100",
                    "Both l1 and l2 are sorted in non-decreasing order."
                ],
                "test_cases": [
                    {"input": {"l1": [1, 2, 4], "l2": [1, 3, 4]}, "output": [1, 1, 2, 3, 4, 4]},
                    {"input": {"l1": [], "l2": []}, "output": []},
                    {"input": {"l1": [], "l2": [0]}, "output": [0]}
                ]
            }
        ]
        
        # Convert to Pydantic models
        questions = [CodingQuestion(**q) for q in sample_questions]
        
        # Save to file
        with open(questions_data_file, "w") as f:
            json.dump([q.model_dump() for q in questions], f, indent=2)
            
except Exception as e:
    logger.error(f"Error loading questions data: {e}")
    # Initialize with empty list if there's an error
    questions = []


@router.get("/", response_model=List[CodingQuestion])
async def get_all_questions(
    difficulty: Optional[str] = Query(None, description="Filter by difficulty level")
):
    """
    Get all coding questions, optionally filtered by difficulty
    """
    if difficulty and difficulty != "all":
        try:
            # Validate the difficulty value
            diff = QuestionDifficulty(difficulty)
            filtered_questions = [q for q in questions if q.difficulty == diff]
            return filtered_questions
        except ValueError:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid difficulty: {difficulty}. Must be one of: easy, medium, hard"
            )
    return questions


@router.get("/search", response_model=List[CodingQuestion])
async def search_questions(q: str = Query(..., description="Search query string")):
    """
    Search questions by keyword in title or description
    """
    if not q:
        raise HTTPException(status_code=400, detail="Search query cannot be empty")
    
    query = q.lower()
    results = [
        question for question in questions
        if query in question.title.lower() or query in question.description.lower()
    ]
    
    return results


@router.get("/{question_id}", response_model=CodingQuestion)
async def get_question_by_id(question_id: int):
    """
    Get a specific coding question by ID
    """
    for question in questions:
        if question.id == question_id:
            return question
    
    raise HTTPException(
        status_code=404,
        detail=f"Question with ID {question_id} not found"
    )
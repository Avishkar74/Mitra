from fastapi import APIRouter, HTTPException, Body
from models.user import User, UserCreate
from models.response import StandardResponse

router = APIRouter()

# Mock users for development
mock_users = [
    {
        "id": 1,
        "username": "demouser",
        "email": "demo@example.com",
        "solved_problems": [1, 2],
        "preferred_languages": ["python", "javascript"]
    }
]

@router.get("/{user_id}", response_model=StandardResponse[User])
async def get_user(user_id: int):
    """
    Get user profile
    """
    for user in mock_users:
        if user["id"] == user_id:
            return StandardResponse(
                data=user,
                message="User retrieved successfully",
                success=True
            )
    
    raise HTTPException(status_code=404, detail="User not found")

@router.post("/", response_model=StandardResponse[User])
async def create_user(user: UserCreate):
    """
    Create a new user
    """
    # Logic to create a new user in the database
    # For now, we'll just return the created user with a mock ID
    new_user = user.model_dump()
    new_user["id"] = len(mock_users) + 1
    new_user["solved_problems"] = []
    
    return StandardResponse(
        data=new_user,
        message="User created successfully",
        success=True
    )

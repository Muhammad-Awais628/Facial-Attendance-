from pydantic import BaseModel, ConfigDict


class ORMBaseSchema(BaseModel):
# reusible parent schema
    model_config = ConfigDict(
        from_attributes=True
    )

# response format for API.
class MessageResponse(BaseModel):
    message: str
    success: bool = True

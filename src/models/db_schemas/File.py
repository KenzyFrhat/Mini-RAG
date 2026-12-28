from pydantic import BaseModel, Field, ConfigDict
from typing import Optional 
from bson.objectid import ObjectId 
from datetime import datetime, timezone


class File(BaseModel):
    id: Optional[ObjectId] = Field(default=None, alias="_id")
    file_project_id : ObjectId
    file_type: str = Field(..., min_length=1)
    file_name: str = Field(..., min_length=1)
    file_size: Optional[int] = Field(default=None, ge=0)
    file_config: Optional[dict] = Field(default=None)
    file_pushed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = ConfigDict(
        arbitrary_types_allowed=True
    )

    @classmethod 
    def get_indexes(cls):
        return [
            {
                "key": [
                    ("file_project_id", 1)

                ], 
                "name": "file_project_id_index_1", 
                "unique": False
            }, 
            {
                "key": [
                    ("file_project_id", 1), 
                    ("file_name", 1)
                ], 
                "name" : "file_project_id_name_index_1", 
                "unique": True
            }
        ]
    
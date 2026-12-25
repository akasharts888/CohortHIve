from core.settings import note_collection
from bson import ObjectId
from datetime import datetime


def update_summary(user_id: str, note_id: str, summary: str):
    result = note_collection.update_one(
        {"user_id": ObjectId(user_id), "noteCards._id": ObjectId(note_id)},
        {
            "$set": {
                "noteCards.$.summary": summary,
                "noteCards.$.updatedAt": datetime.utcnow(),
            }
        },
    )
    return result.modified_count

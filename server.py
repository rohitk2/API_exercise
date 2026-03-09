from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from crud_operations import create, read_, read_by_id, read_by_filter, update, delete
from pydantic import BaseModel

app = FastAPI(title="Sample Data API", description="CRUD API for sample_data")


REQUIRED_CREATE_FIELDS = ("name", "age", "city", "occupation", "salary", "years_experience", "satisfaction_score")


class Record(BaseModel):
    """One model for create (all fields required), update (send only changed fields), and filter (send only filter criteria)."""
    name: Optional[str] = None
    age: Optional[int] = None
    city: Optional[str] = None
    occupation: Optional[str] = None
    salary: Optional[int] = None
    years_experience: Optional[int] = None
    satisfaction_score: Optional[float] = None


# --- Endpoints ---

@app.get("/records", response_model=list[dict])
def list_records(limit: Optional[int] = Query(None, ge=1, description="Max number of records to return")):
    """List all records, optionally limited by `limit`."""
    return read_(num_records=limit)


@app.post("/records/filter", response_model=list[dict])
def filter_records(body: Record):
    """Return records matching the given filters. Send as few or as many columns as you like in the payload; only provided fields are applied as filters (all must match)."""
    kwargs = body.model_dump(exclude_unset=True)
    return read_by_filter(**kwargs)


@app.get("/records/{record_id}", response_model=dict)
def get_record(record_id: int):
    """Get a single record by id."""
    record = read_by_id(record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return record


@app.post("/records", response_model=dict, status_code=201)
def create_record(body: Record):
    """Create a new record. All fields required in payload."""
    data = body.model_dump(exclude_unset=True)
    missing = [f for f in REQUIRED_CREATE_FIELDS if f not in data]
    if missing:
        raise HTTPException(status_code=422, detail=f"Missing required fields: {missing}")
    new_id = create(
        name=data["name"],
        age=data["age"],
        city=data["city"],
        occupation=data["occupation"],
        salary=data["salary"],
        years_experience=data["years_experience"],
        satisfaction_score=data["satisfaction_score"],
    )
    return read_by_id(new_id)


@app.patch("/records/{record_id}", response_model=dict)
def update_record(record_id: int, body: Record):
    """Update a record by id. Send only the fields you want to change."""
    kwargs = body.model_dump(exclude_unset=True)
    if not kwargs:
        raise HTTPException(status_code=400, detail="No fields to update")
    updated = update(record_id, **kwargs)
    if not updated:
        raise HTTPException(status_code=404, detail="Record not found")
    return read_by_id(record_id)


@app.delete("/records/{record_id}", status_code=204)
def delete_record(record_id: int):
    """Delete a record by id."""
    deleted = delete(record_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Record not found")
    return None


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

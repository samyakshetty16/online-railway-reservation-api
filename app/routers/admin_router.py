from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_train_repo
from app.models.models import Train
from app.repositories.train_repository import TrainRepository
from app.schemas.schemas import TrainCreateDto, TrainUpdateDto
from app.services.jwt_service import require_admin

router = APIRouter(prefix="/api/admin", tags=["Admin"], dependencies=[Depends(require_admin)])


@router.post("/add-train")
def add_train(
    dto: TrainCreateDto,
    train_repo: TrainRepository = Depends(get_train_repo),
):
    train = Train(
        train_number=dto.train_number,
        name=dto.name,
        source=dto.source,
        destination=dto.destination,
        departure_time=dto.departure_time,
        arrival_time=dto.arrival_time,
        fare=dto.fare,
        class_=dto.class_,
        quota=dto.quota,
    )
    train_repo.add(train)
    return {"message": "Train added successfully."}


@router.put("/update-train/{train_number}")
def update_train(
    train_number: str,
    dto: TrainUpdateDto,
    train_repo: TrainRepository = Depends(get_train_repo),
):
    if train_number != dto.train_number:
        raise HTTPException(status_code=400, detail="Train number mismatch.")

    train = train_repo.get_by_train_number(train_number)
    if not train:
        raise HTTPException(status_code=404, detail="Train not found.")

    train.name = dto.name
    train.source = dto.source
    train.destination = dto.destination
    train.departure_time = dto.departure_time
    train.arrival_time = dto.arrival_time
    train.fare = dto.fare
    train.class_ = dto.class_
    train.quota = dto.quota
    train_repo.update(train)
    return {"message": "Train updated successfully."}


@router.delete("/delete-train/{train_number}")
def delete_train(
    train_number: str,
    train_repo: TrainRepository = Depends(get_train_repo),
):
    deleted = train_repo.delete(train_number)
    if not deleted:
        raise HTTPException(status_code=404, detail="Train not found.")
    return {"message": "Train deleted successfully."}


@router.get("/all-trains")
def get_all_trains(train_repo: TrainRepository = Depends(get_train_repo)):
    return train_repo.get_all()

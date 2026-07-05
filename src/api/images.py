import shutil
from pathlib import Path

from fastapi import APIRouter, UploadFile
from pydantic import BaseModel, Field

from src.tasks.tasks import resize_image

router = APIRouter(prefix="/images", tags=["Изображение отелей"])


class UploadImageResponse(BaseModel):
	status: str = Field(description="Статус обработки запроса.")
	filename: str = Field(description="Имя исходного загруженного файла.")


@router.post(
	"",
	summary="Загрузка изображения отеля",
	description="Сохраняет исходное изображение и запускает фоновую задачу генерации превью.",
	response_model=UploadImageResponse,
	response_description="Статус загрузки и имя файла.",
)
def upload_image(file: UploadFile):
	image_dir = Path("src/static/images")
	image_dir.mkdir(parents=True, exist_ok=True)
	image_path = str(image_dir / file.filename)
	with open(image_path, "wb+") as new_file:
		shutil.copyfileobj(file.file, new_file)
	resize_image.delay(image_path)
	return UploadImageResponse(status="OK", filename=file.filename)

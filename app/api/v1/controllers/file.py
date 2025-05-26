from fastapi import APIRouter
from fastapi import Depends

from app.api.dependencies.security import authenticate_by_api_key
from app.api.dependencies.usecase import accept_file_scope
from app.api.dependencies.usecase import generate_upload_url_scope
from app.api.v1.models import FileMetaModel
from app.api.v1.schemas.file import AcceptFileSchema
from app.api.v1.schemas.file import CreateFileMetaSchema
from app.api.v1.schemas.file import FileMetaSchema
from app.api.v1.schemas.file import UploadUrlSchema
from app.api.v1.usecases.file.accept import AcceptFileUsecase
from app.api.v1.usecases.file.generate_upload_url import GenerateUploadUrlUsecase

ROUTER = APIRouter(dependencies=[Depends(authenticate_by_api_key)])


@ROUTER.post(
    '/generate_upload_url',
    response_model=UploadUrlSchema,
    name='Метод для получения URL для загрузки файлов',
    description='Метод для получения URL для загрузки файлов. Ответом будет являться '
    'url и дополнительные поля, которые нужно передавать для загрузки. '
    'Ссылка временная.',
)
async def generate_upload_url(
    payload: CreateFileMetaSchema,
    usecase: GenerateUploadUrlUsecase = Depends(generate_upload_url_scope),
) -> UploadUrlSchema:
    return await usecase(data=payload)


@ROUTER.post(
    '/accept',
    response_model=FileMetaSchema,
    name='Метод для подтверждения использования файла.',
    description='Метод для подтверждения использования файла. Следует использовать '
    'только в том случае, когда пользователь подтверждает какое то действие'
    ' с использованием файла. Если пользователь отказался от использования '
    'файла, то эту ручку дергать не нужно!!!',
)
async def accept_file(
    payload: AcceptFileSchema,
    usecase: AcceptFileUsecase = Depends(accept_file_scope),
) -> FileMetaModel:
    return await usecase(data=payload)

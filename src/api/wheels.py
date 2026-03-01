from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import httpx
import logging
from src.config import settings
from src.models.wheel import WheelOut, WheelCreate, WheelUpdate

router = APIRouter(prefix="/wheels", tags=["wheels"])
logger = logging.getLogger(__name__)

SERVER_URL = settings.SERVER_URL


@router.get("/", response_model=List[WheelOut])
async def get_wheels():
    logger.info("Запрос списка всех дисков с сервера")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{SERVER_URL}/wheels/")
            if response.status_code != 200:
                logger.error(f"Ошибка получения дисков: {response.status_code} - {response.text}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Успешно получено {len(data)} дисков")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при получении дисков: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при получении дисков: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/search/", response_model=List[WheelOut])
async def search_wheels(
    name: Optional[str] = Query(None),
    brand: Optional[str] = Query(None),
    model: Optional[str] = Query(None),
    diameter: Optional[int] = Query(None),
    width: Optional[int] = Query(None),
    et: Optional[int] = Query(None),
    dia: Optional[float] = Query(None),
    pcd: Optional[str] = Query(None)
):
    params = {}
    if name: params["name"] = name
    if brand: params["brand"] = brand
    if model: params["model"] = model
    if diameter: params["diameter"] = diameter
    if width: params["width"] = width
    if et: params["et"] = et
    if dia: params["dia"] = dia
    if pcd: params["pcd"] = pcd

    logger.info(f"Поиск дисков с фильтрами: {params}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{SERVER_URL}/wheels/search", params=params)
            if response.status_code != 200:
                logger.error(f"Ошибка поиска дисков: {response.status_code}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Поиск вернул {len(data)} результатов")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при поиске дисков: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при поиске дисков: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/{wheel_id}", response_model=WheelOut)
async def get_wheel(wheel_id: int):
    logger.info(f"Запрос диска с id {wheel_id}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{SERVER_URL}/wheels/{wheel_id}")
            if response.status_code == 404:
                logger.warning(f"Диск с id {wheel_id} не найден")
                raise HTTPException(status_code=404, detail="Диск не найден")
            if response.status_code != 200:
                logger.error(f"Ошибка получения диска {wheel_id}: {response.status_code}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Диск {wheel_id} успешно получен")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при получении диска {wheel_id}: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при получении диска {wheel_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.post("/", response_model=WheelOut, status_code=201)
async def create_wheel(wheel: WheelCreate):
    logger.info(f"Создание нового диска: {wheel.model_dump()}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{SERVER_URL}/wheels/", json=wheel.model_dump())
            if response.status_code not in (200, 201):
                logger.error(f"Ошибка создания диска: {response.status_code} - {response.text}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Диск успешно создан с id {data.get('id')}")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при создании диска: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при создании диска: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.patch("/{wheel_id}", response_model=WheelOut)
async def update_wheel(wheel_id: int, wheel_update: WheelUpdate):
    payload = {k: v for k, v in wheel_update.model_dump().items() if v is not None}
    if not payload:
        logger.info(f"Нет полей для обновления диска {wheel_id}, возвращаем текущий")
        return await get_wheel(wheel_id)

    logger.info(f"Обновление диска {wheel_id} с данными: {payload}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.patch(f"{SERVER_URL}/wheels/{wheel_id}", json=payload)
            if response.status_code == 404:
                logger.warning(f"Диск {wheel_id} не найден для обновления")
                raise HTTPException(status_code=404, detail="Диск не найден")
            if response.status_code != 200:
                logger.error(f"Ошибка обновления диска {wheel_id}: {response.status_code}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Диск {wheel_id} успешно обновлен")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при обновлении диска {wheel_id}: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при обновлении диска {wheel_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.delete("/{wheel_id}")
async def delete_wheel(wheel_id: int):
    logger.info(f"Удаление диска {wheel_id}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.delete(f"{SERVER_URL}/wheels/{wheel_id}")
            if response.status_code == 404:
                logger.warning(f"Диск {wheel_id} не найден для удаления")
                raise HTTPException(status_code=404, detail="Диск не найден")
            if response.status_code != 200:
                logger.error(f"Ошибка удаления диска {wheel_id}: {response.status_code}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Диск {wheel_id} успешно удален")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при удалении диска {wheel_id}: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при удалении диска {wheel_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")
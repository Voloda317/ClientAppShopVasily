from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import httpx
import logging
from src.config import settings
from src.models.tire import TireOut, TireCreate, TireUpdate

router = APIRouter(prefix="/tires", tags=["tires"])
logger = logging.getLogger(__name__)

SERVER_URL = settings.SERVER_URL


@router.get("/", response_model=List[TireOut])
async def get_tires():
    logger.info("Запрос списка всех шин с сервера")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{SERVER_URL}/tires/")
            if response.status_code != 200:
                logger.error(f"Ошибка получения шин: {response.status_code} - {response.text}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Успешно получено {len(data)} шин")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при получении шин: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при получении шин: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.get("/search", response_model=List[TireOut])
async def search_tires(
    name: Optional[str] = Query(None),
    brand: Optional[str] = Query(None),
    model: Optional[str] = Query(None),
    seasons: Optional[str] = Query(None),
    width: Optional[int] = Query(None),
    height: Optional[int] = Query(None),
    radius: Optional[int] = Query(None),
):
    # Собираем параметры красиво и правильно
    params = {
        k: v
        for k, v in {
            "name": name,
            "brand": brand,
            "model": model,
            "seasons": seasons,
            "width": width,
            "height": height,
            "radius": radius,
        }.items()
        if v is not None
    }

    logger.info("Поиск шин с фильтрами: %s", params)

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{SERVER_URL}/tires/search",
                params=params
            )
            response.raise_for_status()
            data = response.json()
            logger.info("Поиск вернул %d результатов", len(data))
            return data

    except httpx.RequestError as e:
        logger.error("Ошибка соединения с сервером: %s", e)
        raise HTTPException(status_code=503, detail="Сервер недоступен")

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail=e.response.text
        )


@router.get("/{tire_id}", response_model=TireOut)
async def get_tire(tire_id: int):
    logger.info(f"Запрос шины с id {tire_id}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{SERVER_URL}/tires/{tire_id}")
            if response.status_code == 404:
                logger.warning(f"Шина с id {tire_id} не найдена")
                raise HTTPException(status_code=404, detail="Шина не найдена")
            if response.status_code != 200:
                logger.error(f"Ошибка получения шины {tire_id}: {response.status_code}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Шина {tire_id} успешно получена")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при получении шины {tire_id}: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при получении шины {tire_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.post("/", response_model=TireOut, status_code=201)
async def create_tire(tire: TireCreate):
    logger.info(f"Создание новой шины: {tire.model_dump()}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{SERVER_URL}/tires/", json=tire.model_dump())
            if response.status_code not in (200, 201):
                logger.error(f"Ошибка создания шины: {response.status_code} - {response.text}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Шина успешно создана с id {data.get('id')}")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при создании шины: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при создании шины: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.patch("/{tire_id}", response_model=TireOut)
async def update_tire(tire_id: int, tire_update: TireUpdate):
    payload = {k: v for k, v in tire_update.model_dump().items() if v is not None}
    if not payload:
        logger.info(f"Нет полей для обновления шины {tire_id}, возвращаем текущую")
        return await get_tire(tire_id)

    logger.info(f"Обновление шины {tire_id} с данными: {payload}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.patch(f"{SERVER_URL}/tires/{tire_id}", json=payload)
            if response.status_code == 404:
                logger.warning(f"Шина {tire_id} не найдена для обновления")
                raise HTTPException(status_code=404, detail="Шина не найдена")
            if response.status_code != 200:
                logger.error(f"Ошибка обновления шины {tire_id}: {response.status_code}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Шина {tire_id} успешно обновлена")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при обновлении шины {tire_id}: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при обновлении шины {tire_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@router.delete("/{tire_id}")
async def delete_tire(tire_id: int):
    logger.info(f"Удаление шины {tire_id}")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.delete(f"{SERVER_URL}/tires/{tire_id}")
            if response.status_code == 404:
                logger.warning(f"Шина {tire_id} не найдена для удаления")
                raise HTTPException(status_code=404, detail="Шина не найдена")
            if response.status_code != 200:
                logger.error(f"Ошибка удаления шины {tire_id}: {response.status_code}")
                raise HTTPException(status_code=response.status_code, detail=response.text)
            data = response.json()
            logger.info(f"Шина {tire_id} успешно удалена")
            return data
    except httpx.RequestError as e:
        logger.error(f"Ошибка соединения с сервером при удалении шины {tire_id}: {e}")
        raise HTTPException(status_code=503, detail="Сервер временно недоступен")
    except Exception as e:
        logger.error(f"Неожиданная ошибка при удалении шины {tire_id}: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")
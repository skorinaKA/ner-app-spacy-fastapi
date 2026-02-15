import os
import io
import base64
import asyncio
from collections import Counter
from typing import List, Dict

import spacy
from spacy import displacy
import matplotlib.pyplot as plt
from fastapi import FastAPI, Request, Form, File, UploadFile, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Глобальный кэш загруженных моделей и список доступных имён
LOADED_MODELS: Dict[str, spacy.Language] = {}
MODEL_NAMES: List[str] = list(spacy.info()['pipelines'].keys())


def get_model(name: str) -> spacy.Language:
    """Загружает модель spaCy по имени ( lazy‑загрузка )"""
    if name not in LOADED_MODELS:
        try:
            LOADED_MODELS[name] = spacy.load(name)
        except OSError:
            # Если модель не найдена, скачиваем её
            os.system(f"python -m spacy download {name}")
            LOADED_MODELS[name] = spacy.load(name)
    return LOADED_MODELS[name]


def plot_entity_distribution(counter: Counter) -> str | None:
    """Строит столбчатую диаграмму частот типов сущностей и возвращает её как base64‑строку"""
    if not counter:
        return None
    fig, ax = plt.subplots()
    ax.bar(counter.keys(), counter.values())
    ax.set_title("Entity Type Frequency")
    ax.set_ylabel("Count")
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close(fig)
    buf.seek(0)
    img_data = base64.b64encode(buf.read()).decode('utf-8')
    return f"data:image/png;base64,{img_data}"


# Pydantic модели для JSON‑запросов
class EntityRequest(BaseModel):
    text: str
    model: str = "en_core_web_sm"


class UpdateRequest(BaseModel):
    model: str


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Главная страница с формой"""
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "models": MODEL_NAMES}
    )


@app.post("/entity", response_class=HTMLResponse)
async def entity(
    request: Request,
    model: str = Form("en_core_web_sm"),
    entity_type: List[str] = Form([]),
    text: str = Form(""),
    file: UploadFile = File(None)
):
    """Обработка текста из формы или файла, отображение NER и графика"""
    # Получаем текст либо из поля формы, либо из загруженного файла
    if text.strip():
        content = text
    elif file and file.filename:
        content = (await file.read()).decode('utf-8', errors='ignore')
    else:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "error": "No text provided.", "models": MODEL_NAMES}
        )

    nlp = get_model(model)
    doc = nlp(content)

    # Фильтрация по типам сущностей, если выбраны
    if entity_type:
        doc.ents = [ent for ent in doc.ents if ent.label_ in entity_type]

    # Визуализация сущностей (displaCy)
    html = displacy.render(doc, style='ent', jupyter=False)

    # Статистика и график
    labels = [ent.label_ for ent in doc.ents]
    counter = Counter(labels)
    chart = plot_entity_distribution(counter)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "html": html,
            "text": content,
            "models": MODEL_NAMES,
            "chart": chart
        }
    )


@app.post("/api/entity")
async def api_entity(request_data: EntityRequest):
    """JSON API для извлечения сущностей"""
    if request_data.model not in MODEL_NAMES:
        raise HTTPException(status_code=400, detail="Model not supported")

    nlp = get_model(request_data.model)
    doc = nlp(request_data.text)

    entities = [
        {
            "text": ent.text,
            "label": ent.label_,
            "start_char": ent.start_char,
            "end_char": ent.end_char
        }
        for ent in doc.ents
    ]

    return {"entities": entities}


@app.post("/update")
async def update_models(request_data: UpdateRequest):
    """Скачивает новую модель и обновляет глобальный список MODEL_NAMES"""
    model_name = request_data.model

    # os.system – блокирующая операция, выполняем в пуле потоков
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, os.system, f"python -m spacy download {model_name}")

    # Обновляем список доступных моделей
    spacy.load(model_name)
    global MODEL_NAMES
    MODEL_NAMES = list(spacy.info()['pipelines'].keys())

    return {"success": "Model downloaded"}


@app.get("/models")
async def get_models():
    """Возвращает словарь доступных моделей spaCy"""
    return spacy.info()['pipelines']

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
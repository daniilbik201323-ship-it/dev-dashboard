from fastapi import FastAPI, Depends, Request
from fastapi.templating import Jinja2Templates
import httpx
import asyncio
from src.app.schemas import Urls


app = FastAPI()

templates = Jinja2Templates(directory="src/app/templates")

# Отдачи HTML-файла
@app.get('/')
async def get_index(request: Request):
    return templates.TemplateResponse(
        'index.html',
        context={'request': request}
    )

# Чек доменов
@app.post('/check/urls')
async def check_urls(urls: Urls, timeout: int = 5):
    sem = asyncio.Semaphore(10)
    async def fetch_one(client, url: str):
        try:
            async with sem:
                async with asyncio.timeout(timeout):
                    res = await client.get(url)
                    if res.status_code == 200:
                        return {'status': 'ok', 'url': url}
                    elif res.status_code == 404:
                        return {'status': 'NotFound'}
        except httpx.TimeoutException:
            return {'status': 'TimeoutError', 'url': url}
        except httpx.ConnectError:
            return {'status': 'ConnectError', 'url': url}
        except Exception as e:
            return {'status': 'error', 'url': url}

    async with httpx.AsyncClient() as client:
        tasks = [fetch_one(client, url) for url in urls]
        result = asyncio.gather(*tasks)
    if result:
        return {'result': result}
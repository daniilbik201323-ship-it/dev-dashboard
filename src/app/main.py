from fastapi import FastAPI, Depends, Request
from fastapi.templating import Jinja2Templates
import httpx
import asyncio
from src.app.schemas import Urls


app = FastAPI()

templates = Jinja2Templates(directory="src/app/templates")

# Роут отдачи HTML-файла
@app.get('/')
async def get_index(request: Request):
    return templates.TemplateResponse(
        'index.html',
        context={'request': request}
    )

@app.post('/check/urls')
async def check_urls(request: Request, urls: Urls, timeout: int):
    sem = httpx.Semaphore(10)
    async def fetch_urls(client, url: str):
        try:
            async with sem:
                async with asyncio.timeout(timeout):
                    res = await client.get(urls)
                    if res.status_code == 200:
                        return {'status': 'ok'}
                    elif res.status_code == 404:
                        return {'status': 'NotFound'}
        except httpx.TimeoutException:
            return {'status': 'TimeoutError'}
        except httpx.ConnectError:
            return {'status': 'ConnectError'}
        except Exception as e:
            return {'status': 'error'}

    async with httpx.AsyncClient() as client:
        tasks = [url for url in urls]
        result = asyncio.gather(*tasks)
    if result:
        return {'result': result}
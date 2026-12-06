# Student Media Portal — DevOps СӨЖ №15, 29-нұсқа

Студенттік жаңалықтар порталының оқу прототипі. Flask API, PostgreSQL, Docker Compose және GitHub Actions қолданылады.

## Функциялар
- Жаңалық санаттарын қосу және көру
- Жаңалықтарды жариялау және тізімдеу
- Пікір қалдыру (алдымен модерацияға түседі)
- Пікірді мақұлдау/қабылдамау
- `/health` арқылы PostgreSQL байланысын тексеру

## Іске қосу
1. `.env.example` файлын `.env` деп көшіріп, құпиясөзді өзгертіңіз.
2. `docker compose up -d --build`
3. `http://localhost:5000/health` ашыңыз.

## API мысалдары
```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:5000/api/categories -ContentType "application/json" -Body '{"name":"Campus"}'
Invoke-RestMethod -Method Post -Uri http://localhost:5000/api/news -ContentType "application/json" -Body '{"title":"Welcome","content":"First student news","author":"Editor","category_id":1}'
Invoke-RestMethod -Uri http://localhost:5000/api/news
```

## Архитектура
```mermaid
flowchart TD
  U[Student / Browser] --> A[Flask REST API :5000]
  A --> D[(PostgreSQL :5432)]
  D --> V[(Docker named volume)]
  G[GitHub Repository] --> C[GitHub Actions CI]
  C --> T[Compile + pytest + Docker build]
  A --> H[/health]
```

## Скрипттер
- `scripts/deploy.sh` — контейнерлерді жинақтап іске қосу
- `scripts/status.sh` — контейнерлер мен health endpoint күйін тексеру
- `scripts/backup.sh` — PostgreSQL дампын жасау
- `scripts/restore.sh` — дамптан қалпына келтіру

## Тестілеу
```powershell
python -m pip install -r requirements.txt
python -m pytest -v
```

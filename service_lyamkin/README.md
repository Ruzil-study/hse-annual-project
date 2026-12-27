# Оценка риска мошенничества при онлайн-платежах

Сервис на FastAPI оценивает риск мошенничества для одной транзакции и сохраняет результат в PostgreSQL. Модель обучена на данных IEEE-CIS Fraud Detection и готова к работе.

## Запуск

Для запуска нужен Docker с Docker Compose. Откройте Git Bash в каталоге `service_lyamkin` с файлом `compose.yaml`.

При первом запуске команды ниже создадут `.env` с паролями для PostgreSQL и администратора API, а также с ключом подписи JWT. Можно заранее заполнить `.env` по образцу `.env.example`.

```bash
if [ ! -f .env ]; then
  for name in POSTGRES_PASSWORD ADMIN_PASSWORD JWT_SECRET; do
    echo "$name=$(openssl rand -hex 32)"
  done > .env
fi

docker compose up --build -d
```

Откройте [Swagger UI](http://localhost:8000/docs) или [проверьте готовность сервиса](http://localhost:8000/health). Порт можно изменить в `.env` через переменную `PORT`.

Для остановки выполните `docker compose down`. История сохранится в томе PostgreSQL. Файл `.env` храните локально и не добавляйте в Git.

## Пример запроса

```bash
curl -s http://localhost:8000/forward \
  -H 'Content-Type: application/json' \
  -d '{
    "TransactionAmt": 28.035, "ProductCD": "C", "C1": 5, "C13": 2,
    "missing_count": 87, "card6": "credit", "DeviceType": "desktop",
    "D1": 0, "D15": 21, "V257": 3
  }'
```

При успешной записи сервис возвращает `201 Created`.

```json
{"id": 1, "product": "C", "fraud_score": 0.64, "created_at": "2026-12-14T17:42:33Z"}
```

`fraud_score` — доля мошеннических транзакций среди 75 ближайших соседей в обучающей выборке. В примере это 48 из 75, то есть **0,64**.

- Обязательны `TransactionAmt`, `ProductCD`, `C1`, `C13` и `missing_count`.
- `missing_count` — число пропусков среди 432 исходных признаков. В `EDA_lyamkin.ipynb` его вычисляют до заполнения пропусков в категориальных признаках.
- `card6`, `DeviceType`, `D1`, `D15` и `V257` можно опустить или передать как `null`.

## Методы API

| Запрос | Назначение |
|---|---|
| `GET /info` | Описание сервиса и модели |
| `GET /health` | Проверка готовности сервиса и доступности базы данных |
| `POST /forward` | Оценка риска и сохранение результата |
| `GET /history` | История прогнозов в обратном хронологическом порядке |
| `POST /token` | Выдача JWT на один час |
| `DELETE /history` | Удаление всей истории. Требуется JWT |

В запросе `GET /history?product=C&limit=20&offset=0` параметр `product` фильтрует записи по продукту, `limit` задаёт размер страницы (1–100), `offset` — число записей, которые нужно пропустить.

`401` — ошибка аутентификации, `422` — некорректные входные данные, `503` при проверке готовности — история недоступна.

### Авторизация для удаления истории

- В Swagger UI нажмите **Authorize**, введите имя пользователя `admin` и пароль из `ADMIN_PASSWORD`.
- При прямом запросе к API передайте `username` и `password` как поля формы в `POST /token`. Для `DELETE /history` укажите значение `access_token` в заголовке `Authorization: Bearer <токен>`.

## Тесты

Тесты запускаются в контейнере API и используют временную базу SQLite.

```bash
docker compose exec -T api python -m pytest -q -p no:cacheprovider
```

## Обучение модели

В `ML_lyamkin.ipynb` для обучения методом *k* ближайших соседей (KNN) использованы первые 126 дней наблюдений. Число соседей подобрано на данных за дни 127–154. На тестовой выборке (дни 155–182) значение метрики **Average Precision (AP) составило 0,3954**.

Для повторного обучения поместите `train_transaction.csv` и `train_identity.csv` в `data/raw/` в корне репозитория. Выполните все ячейки `EDA_lyamkin.ipynb`. Затем запустите обучение из каталога сервиса в окружении Python 3.13.

```bash
python -m pip install -r requirements.txt
python train.py ../data/processed/prepared_lyamkin.csv
```

Скрипт обновит `model/knn.joblib`. Для применения новой модели выполните `docker compose up --build -d`.

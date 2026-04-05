### Тест-кейсы API

### Позитивные сценарии

- TC-P01 - Создание объявления  - POST `/api/1/item` с `sellerId`, `name`, `price`, `statistics` (все счётчики > 0) - HTTP 200, в теле есть текст статуса с UUID объявления 
- TC-P02 - Получение объявления по id - Объявление создано - GET `/api/1/item/{id}` - HTTP 200, JSON-массив, первый элемент содержит те же `id`, `sellerId`, `name`, `price`, вложенную `statistics` 
- TC-P03 - Список объявлений продавца - У продавца есть >=2 объявления - GET `/api/1/{sellerId}/item` - HTTP 200, массив включает созданные id 
- TC-P04 - Статистика по item id - Объявление создано с заданной статистикой - GET `/api/1/statistic/{id}` - HTTP 200, массив объектов с `likes`, `viewCount`, `contacts`, совпадающими с заданными 
- TC-P05 - Удаление объявления - Объявление существует - DELETE `/api/2/item/{id}` - HTTP 200 
- TC-P06 - Контент-тип ответа - Любой успешный GET с `Accept: application/json` - Проверить заголовок `Content-Type` - Содержит `application/json` 

---

### Негативные сценарии

- TC-N01 - Несуществующий id - GET `/api/1/item/{случайный UUID}` - HTTP 404 
- TC-N02 - Создание без обязательного поля - POST без `name` - HTTP 400 
- TC-N03 - Некорректная статистика (нули) - POST со `statistics`: все поля 0 - HTTP 400

---

### Корнер-кейсы и идемпотентность

- TC-C01 - POST не идемпотентен - Два одинаковых POST подряд с одним телом - Два разных `id` в ответах (два объявления)
- TC-C02 - Удаление и повторное чтение - DELETE затем GET того же id - GET возвращает 404

---

### Нефункциональные и прочие проверки

- TC-NF01 - Время ответа - Запросы выполняются в разумных пределах; при нестабильности стенда возможны 504 — в автотестах предусмотрены повторы 
- TC-NF02 - Уникальность id - Каждое успешное создание даёт новый UUID в ответе

---

### E2E (дополнительное задание)

- TC-E01 - Полный цикл объявления - POST → GET по id → GET списка продавца → GET статистики → DELETE → GET 404 - На каждом шаге ожидаемые коды и данные; после удаления объявление не находится
- TC-E02 - Минимальный сценарий - POST → GET по id - Созданное объявление читается с тем же `id`

Автотесты: `test_e2e_full_item_lifecycle`, `test_e2e_minimal_create_and_read` в `test_e2e.py`

---

### Сопоставление с автотестами

- `test_e2e_full_item_lifecycle` - TC-E01
- `test_e2e_minimal_create_and_read` - TC-E02
- `test_create_get_item_e2e` - TC-P01, TC-P02
- `test_get_items_by_seller` - TC-P03
- `test_get_statistic_by_item_id` - TC-P04
- `test_get_item_not_found` - TC-N01
- `test_create_validation_zero_statistics_rejected` - TC-N03
- `test_create_validation_missing_name` - TC-N02
- `test_post_not_idempotent_two_creates_two_ids` - TC-C01
- `test_response_json_content_type` - TC-P06
- `test_delete_item_returns_ok` - TC-P05
- `test_get_item_after_delete_not_found` - TC-C02

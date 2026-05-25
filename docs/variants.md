# Варианты индивидуальных заданий

Номер варианта определяет предметную область и техническое задание на доработку базового проекта **«Корочки.есть»**. Схема БД, серверная часть и REST API сохраняются; модификации затрагивают:

- структуру таблиц (DDL: `CREATE TABLE`, `ALTER TABLE`);
- бизнес-логику в `backend/app.py` (новые маршруты, валидация, JOIN-запросы);
- клиентские формы (`frontend/*.html`) и `fetch`-вызовы;
- отчётную документацию (терминология предметной области).

---

## Таблица вариантов

| № | Предметная область | Описание системы | Техническое задание на доработку |
|:--:|---|---|---|
| 1 | Онлайн-курсы ДПО | Каталог учебных курсов, заявки на обучение, статусы прохождения | `CREATE TABLE courses(id, name, hours, price)`; `ALTER TABLE applications ADD course_id INT, FOREIGN KEY → courses(id)`; в форме создания заявки — `<select>` из `courses` |
| 2 | Библиотека | Каталог изданий, заявки на бронирование книг | Таблица `books(id, title, author, isbn, in_stock)`; FK `applications.book_id`; INSERT-валидация `in_stock > 0` |
| 3 | Поликлиника | Запись пациентов на приём к врачу | Таблица `doctors(id, full_name, specialty)`; FK `applications.doctor_id`; серверная проверка `start_date >= CURDATE()` |
| 4 | Фитнес-клуб | Запись на групповые тренировки | Таблица `trainings(id, name, hall, capacity, trainer)`; FK `applications.training_id`; ограничение по `capacity` через `COUNT(*)` |
| 5 | Автосервис | Заявки на ремонт и техническое обслуживание | Поле `car_model VARCHAR(100)`, `vin VARCHAR(17)`; `UNIQUE(user_id, vin, start_date)` для предотвращения дубликатов |
| 6 | Парикмахерская | Запись на услуги стилистов | Таблица `services(id, name, price DECIMAL(8,2), duration_min)`; FK `applications.service_id`; SUM по чеку |
| 7 | Столовая | Предзаказ блюд на дату | Поле `comment TEXT`; таблица `menu(id, dish, weight, price, available_date)` |
| 8 | Хостел | Бронирование койко-мест | Поля `check_in DATE`, `check_out DATE`; CHECK `check_out > check_in`; SQL-проверка пересечения дат |
| 9 | Кинотеатр | Бронирование билетов на сеансы | `sessions(id, film, hall, start_at DATETIME, free_seats)`; FK `applications.session_id`; декремент `free_seats` транзакцией |
| 10 | Такси | Заявки на поездку | Поля `from_address VARCHAR(200)`, `to_address VARCHAR(200)`, `distance_km DECIMAL(5,1)`; расчёт стоимости на backend |
| 11 | Ветклиника | Запись питомцев на приём | `pets(id, user_id, name, species, age)`; FK `applications.pet_id`; список питомцев пользователя в форме |
| 12 | Детский сад | Заявки на зачисление в группу | `groups(id, age_min, age_max, teacher, capacity)`; FK `applications.group_id`; проверка возраста ребёнка |
| 13 | Химчистка | Приём вещей в обработку | Поле `item_description TEXT`, `weight_kg DECIMAL(4,2)`, расчёт стоимости через `tariffs(type, price_per_kg)` |
| 14 | Прокат инструментов | Краткосрочная аренда оборудования | `tools(id, name, quantity, deposit DECIMAL)`; контроль остатка `quantity > 0` при INSERT |
| 15 | Турагентство | Подбор и бронирование туров | `tours(id, country, hotel, start_date, end_date, price)`; FK `applications.tour_id` |
| 16 | Фотостудия | Запись на фотосессии | Перечисление `package_type ENUM('portrait','wedding','family','reportage')`; поле `duration_hours INT` |
| 17 | Репетиторский центр | Запись к репетитору по предмету | `subjects(id, name)`, `tutors(id, full_name, subject_id)`; цепочка FK от заявки до репетитора |
| 18 | Музыкальная школа | Запись на индивидуальные занятия | Поле `instrument VARCHAR(50)`; `lessons_per_week TINYINT CHECK (1..7)` |
| 19 | Спортивная секция | Запись детей в секции | `sections(id, sport, age_group, schedule)`; FK `applications.section_id` |
| 20 | Доставка воды | Заказ бутилированной воды | Поле `bottle_count INT CHECK (bottle_count > 0)`; `delivery_date DATE`; время доставки |
| 21 | Прокат велосипедов | Аренда велосипедов | `bikes(id, model, serial_no, status ENUM('free','rented','repair'))`; смена статуса при выдаче |
| 22 | Коворкинг | Бронирование рабочих мест | Поля `hours_count TINYINT`, `seat_number INT`; контроль занятости через `BETWEEN` |
| 23 | Кружок робототехники | Запись на мастер-классы | `workshops(id, topic, age_min, age_max, place_count)`; контроль `place_count` |
| 24 | Языковая школа | Запись на курс языка | `languages(id, name, level ENUM('A1','A2','B1','B2','C1','C2'))`; FK `applications.language_id` |
| 25 | Курсы для детей | Запись ребёнка на занятия | `children(id, parent_id, full_name, birth_date)`; вычисление возраста через `TIMESTAMPDIFF(YEAR, ...)` |
| 26 | Автошкола | Запись на обучение вождению | `license_category ENUM('A','B','C','D')`; `practice_hours INT`; статус сдачи экзаменов |
| 27 | Стоматология | Запись на лечение | `procedures(id, name, price, duration_min)`; FK `applications.procedure_id`; история визитов пациента |
| 28 | Груминг | Запись питомцев на стрижку | Поля `breed VARCHAR(50)`, `weight_kg DECIMAL(4,1)`; коэффициент стоимости от веса |
| 29 | Цветочный магазин | Заказ букетов с доставкой | Поле `delivery_address VARCHAR(200)`, `delivery_time TIME`; справочник `flowers` с остатками |
| 30 | IT-курсы | Запись на модули обучения | `modules(id, track, name, duration_weeks)`; уникальный индекс `UNIQUE(user_id, module_id)` против повторной записи |
| 31 | Шиномонтаж | Заявки на сезонную смену шин | `tires(id, size, season ENUM('summer','winter','allseason'))`; поле `car_number VARCHAR(15)` |
| 32 | СТО грузового транспорта | Обслуживание грузовиков | Поля `vin VARCHAR(17) UNIQUE`, `mileage_km INT`; справочник `services` с ценой |
| 33 | Прачечная | Приём белья на стирку | Поле `weight_kg DECIMAL(4,2)`, `tariff ENUM('standard','express')`; расчёт стоимости |
| 34 | Книжный магазин | Бронирование книг с самовывозом | `books(id, title, author, price, in_stock)`; вычитание остатка при INSERT заявки |
| 35 | Барбершоп | Запись к мастеру | `barbers(id, full_name, schedule JSON)`; FK `applications.barber_id`; контроль слотов |
| 36 | Массажный салон | Запись на процедуры | `massage_types(id, name, duration_min, price)`; ENUM `gender_preference` мастера |
| 37 | Юридическая консультация | Заявки на консультации | `lawyers(id, full_name, specialization)`; `consultation_type ENUM('online','offline')` |
| 38 | Нотариус | Запись на нотариальные действия | `document_types(id, name, state_fee DECIMAL)`; FK `applications.document_type_id` |
| 39 | Бюро переводов | Заявки на перевод документов | Поля `source_lang VARCHAR(20)`, `target_lang VARCHAR(20)`, `pages INT`; расчёт по тарифу |
| 40 | Доставка еды | Заказ блюд из ресторана | `restaurants(id, name, address)`, `menu_items(id, restaurant_id, name, price)`; JOIN для отображения |
| 41 | Аренда автомобилей | Краткосрочная аренда машин | `cars(id, model, plate VARCHAR(15), status)`; контроль пересечения дат `check_in/check_out` |
| 42 | Художественная мастерская | Запись на мастер-классы по живописи | `art_classes(id, technique, level, materials_included BOOL)` |
| 43 | Кулинарные курсы | Запись на занятия по кулинарии | `culinary_courses(id, cuisine, duration_hours, chef)` |
| 44 | Школа танцев | Запись на занятия по направлению | `dance_styles(id, name, level)`; FK `applications.style_id` |
| 45 | Картинг-клуб | Бронирование заезда на картинге | `tracks(id, length_m, max_speed)`; поле `laps INT CHECK (laps BETWEEN 5 AND 50)` |
| 46 | Боулинг-клуб | Бронирование дорожек | `lanes(id, number, status)`; контроль занятости по `start_at`/`end_at` |
| 47 | Бильярдный клуб | Бронирование столов | `tables(id, type ENUM('pool','russian','snooker'))`; `hours_count` для оплаты |
| 48 | Антикафе | Бронирование зала по тарифу «время» | Поле `minutes_count INT`; расчёт стоимости по минутному тарифу |
| 49 | Тиры | Запись на стрельбу | `weapon_types(id, name, calibre)`; `shots_count INT`; контроль возраста ≥ 18 |
| 50 | Аквапарк | Покупка абонементов | `tariffs(id, name, hours, price)`; `visitor_count INT`; групповая скидка |

В таблицу включены 50 вариантов: первые 30 — основной список, варианты 31–50 — резерв для подгрупп с увеличенной численностью.

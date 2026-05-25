from pathlib import Path
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path("/Users/gvadoskricloud.com/Desktop/RVMP.PM.05-method")
OUT = Path("/Users/gvadoskricloud.com/Desktop/Отчет_ПМ05_шаблон_web_flask_mysql.docx")
VARIANTS_MD = ROOT / "docs" / "variants.md"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_border(cell, color="BFBFBF", size="8"):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_borders = tc_pr.first_child_found_in("w:tcBorders")
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = "w:{}".format(edge)
        element = tc_borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            tc_borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_cell_width(cell, width_cm):
    cell.width = Cm(width_cm)
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(int(width_cm * 567)))
    tc_w.set(qn("w:type"), "dxa")


def keep_with_next(paragraph):
    paragraph.paragraph_format.keep_with_next = True


def style_run(run, bold=False, italic=False, size=None, color=None):
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_heading(doc, text, level):
    p = doc.add_heading(text, level=level)
    keep_with_next(p)
    return p


def add_info_box(doc, text):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_cell_width(table.cell(0, 0), 0.8)
    set_cell_width(table.cell(0, 1), 15.2)
    table.cell(0, 0).text = "i"
    table.cell(0, 1).text = text
    for row in table.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, "EAF2F8")
            set_cell_border(cell, "9ECAE1")
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)
    table.cell(0, 0).paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    table.cell(0, 0).paragraphs[0].runs[0].bold = True


def add_placeholder(doc, caption):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    cell = table.cell(0, 0)
    set_cell_width(cell, 15.8)
    set_cell_shading(cell, "F2F2F2")
    set_cell_border(cell, "A6A6A6")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(22)
    p.paragraph_format.space_after = Pt(22)
    r = p.add_run("МЕСТО ДЛЯ СКРИНШОТА")
    style_run(r, bold=True, size=11, color="666666")
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.style = "Caption"


def add_table(doc, headers, rows, widths=None, header_fill="D9EAF7", font_size=9):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    hdr = table.rows[0].cells
    for i, text in enumerate(headers):
        hdr[i].text = text
        set_cell_shading(hdr[i], header_fill)
        set_cell_border(hdr[i])
        if widths:
            set_cell_width(hdr[i], widths[i])
        for p in hdr[i].paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(font_size)
    for row in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = str(text)
            cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_border(cells[i])
            if widths:
                set_cell_width(cells[i], widths[i])
            for p in cells[i].paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for r in p.runs:
                    r.font.size = Pt(font_size)
    doc.add_paragraph()
    return table


def add_lines(doc, count=3):
    for _ in range(count):
        p = doc.add_paragraph("_" * 86)
        p.paragraph_format.space_after = Pt(2)


def add_code_box(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    cell = table.cell(0, 0)
    set_cell_width(cell, 15.8)
    set_cell_shading(cell, "F7F7F7")
    set_cell_border(cell, "D0D0D0")
    p = cell.paragraphs[0]
    for line in text.splitlines():
        r = p.add_run(line)
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(8.5)
        p.add_run("\n")


def parse_variants():
    text = VARIANTS_MD.read_text(encoding="utf-8")
    rows = []
    in_table = False
    for line in text.splitlines():
        if line.startswith("| № | Предметная область |"):
            in_table = True
            continue
        if in_table:
            if not line.startswith("|"):
                if rows:
                    break
                continue
            normalized = line.replace("|", "").replace("-", "").replace(":", "").strip()
            if not normalized:
                continue
            parts = [p.strip().replace("`", "") for p in line.strip("|").split("|")]
            if len(parts) == 4 and parts[0].isdigit():
                rows.append(parts)
    return rows


def configure_document(doc):
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    for name, size in (("Heading 1", 15), ("Heading 2", 14), ("Heading 3", 13)):
        style = styles[name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)

    styles["Caption"].font.name = "Times New Roman"
    styles["Caption"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    styles["Caption"].font.size = Pt(10)
    styles["Caption"].font.italic = True


def add_cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("ОТЧЕТ\n")
    style_run(r, bold=True, size=16)
    r = p.add_run("о выполнении производственной практики\n")
    style_run(r, size=14)
    r = p.add_run("ПМ.05 Проектирование и разработка информационных систем")
    style_run(r, bold=True, size=14)

    doc.add_paragraph()
    rows = [
        ("Образовательная организация", "[ НАИМЕНОВАНИЕ ОРГАНИЗАЦИИ ]"),
        ("Специальность", "[ КОД И НАИМЕНОВАНИЕ СПЕЦИАЛЬНОСТИ ]"),
        ("Группа", "[ НОМЕР ГРУППЫ ]"),
        ("Обучающийся", "[ ФИО СТУДЕНТА ]"),
        ("Руководитель практики", "[ ФИО РУКОВОДИТЕЛЯ ]"),
        ("Форма выполнения", "Web-приложение: Flask + MySQL + HTML/CSS/JS"),
        ("Номер варианта", "[ НОМЕР ВАРИАНТА ]"),
        ("Тема / предметная область", "[ ПРЕДМЕТНАЯ ОБЛАСТЬ ПО ВАРИАНТУ ]"),
        ("Самостоятельная доработка", "[ САМОСТОЯТЕЛЬНАЯ ДОРАБОТКА ПО ВАРИАНТУ ]"),
        ("Ссылка на Git-репозиторий", "[ ССЫЛКА НА GIT-РЕПОЗИТОРИЙ ]"),
    ]
    add_table(doc, ["Поле", "Значение"], rows, widths=[5.0, 11.0])
    for _ in range(7):
        doc.add_paragraph()
    p = doc.add_paragraph("[ ГОРОД ], [ ГОД ]")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()


def add_contents(doc):
    add_heading(doc, "СОДЕРЖАНИЕ", 1)
    lines = [
        "Введение ........................................................................ 3",
        "Этап 1. Анализ предметной области и индивидуального варианта ............. 4",
        "1.1 Описание предметной области .......................................... 4",
        "1.2 Пользователи, роли и сценарии работы ................................. 5",
        "1.3 Структура страниц веб-приложения ..................................... 6",
        "Этап 2. Проектирование базы данных и архитектуры веб-приложения .......... 8",
        "2.1 ER-модель и описание таблиц .......................................... 8",
        "2.2 Архитектура Flask + MySQL ............................................ 10",
        "2.3 API-маршруты и структура проекта ..................................... 11",
        "Этап 3. Реализация регистрации, авторизации и валидации ................. 13",
        "3.1 Регистрация пользователя ............................................. 13",
        "3.2 Авторизация и хеширование паролей .................................... 14",
        "3.3 Валидация данных ..................................................... 15",
        "Этап 4. Реализация заявок, панели администратора и доработки ............ 17",
        "4.1 Создание и просмотр заявок ........................................... 17",
        "4.2 Панель администратора и статусы ...................................... 18",
        "4.3 Самостоятельная доработка по варианту ................................ 20",
        "Этап 5. Тестирование, Git и оформление результата ........................ 21",
        "Заключение ..................................................................... 24",
        "Список использованных источников ............................................... 25",
        "Приложение А. 50 вариантов предметных областей ................................. 26",
    ]
    for line in lines:
        p = doc.add_paragraph(line)
        p.paragraph_format.space_after = Pt(1)
    doc.add_page_break()


def build():
    doc = Document()
    configure_document(doc)
    add_cover(doc)
    add_contents(doc)

    add_heading(doc, "ВВЕДЕНИЕ", 1)
    add_info_box(doc, "Заполните раздел после завершения проекта: укажите цель практики, номер варианта, выбранную предметную область, стек технологий и основные реализованные модули.")
    doc.add_paragraph("Цель производственной практики:")
    add_lines(doc, 3)
    doc.add_paragraph("Предметная область и назначение информационной системы:")
    add_lines(doc, 4)
    doc.add_paragraph("Используемый стек технологий: Python, Flask, MySQL/MariaDB, PyMySQL, HTML, CSS, JavaScript, phpMyAdmin, Git.")
    add_lines(doc, 2)
    doc.add_page_break()

    add_heading(doc, "Этап 1. Анализ предметной области и индивидуального варианта", 1)
    add_heading(doc, "1.1 Описание предметной области", 2)
    add_info_box(doc, "Опишите организацию или процесс, который автоматизируется. Используйте термины своего варианта из приложения А.")
    doc.add_paragraph("[ ПРЕДМЕТНАЯ ОБЛАСТЬ ПО ВАРИАНТУ ] —")
    add_lines(doc, 5)
    add_heading(doc, "1.2 Пользователи, роли и сценарии работы", 2)
    add_table(doc, ["Роль", "Пользователь", "Разрешенные действия"], [
        ("Гость", "Неавторизованный посетитель", "Открытие страниц регистрации и авторизации"),
        ("Пользователь", "Клиент / заявитель по варианту", "Регистрация, вход, создание и просмотр своих заявок, отзыв"),
        ("Администратор", "Сотрудник организации", "Просмотр всех заявок, изменение статуса, контроль данных"),
    ], widths=[3.2, 5.2, 7.6])
    doc.add_paragraph("Основной сценарий работы пользователя:")
    add_lines(doc, 4)
    add_heading(doc, "1.3 Структура страниц веб-приложения", 2)
    add_table(doc, ["Страница", "Назначение", "Основные элементы"], [
        ("/login", "Авторизация", "логин, пароль, кнопка входа, переход к регистрации"),
        ("/register", "Регистрация", "логин, пароль, ФИО, телефон, email"),
        ("/applications", "Просмотр заявок пользователя", "таблица заявок, статусы, форма отзыва"),
        ("/create_application", "Создание заявки", "курс/услуга, дата, способ оплаты, отправка заявки"),
        ("/admin", "Панель администратора", "список всех заявок, изменение статуса"),
    ], widths=[3.5, 4.4, 8.1])
    add_placeholder(doc, "Рисунок 1 — Структура страниц веб-приложения")
    doc.add_page_break()

    add_heading(doc, "Этап 2. Проектирование базы данных и архитектуры веб-приложения", 1)
    add_heading(doc, "2.1 ER-модель и описание таблиц", 2)
    add_info_box(doc, "Вставьте ER-диаграмму и опишите таблицы. Минимально нужны таблицы ролей, пользователей, заявок, статусов, способов оплаты и отзывов.")
    add_placeholder(doc, "Рисунок 2 — ER-диаграмма базы данных")
    add_table(doc, ["Таблица", "Назначение", "Ключевые поля"], [
        ("roles", "Роли пользователей", "id, name"),
        ("users", "Учетные записи", "id, login, password_hash, full_name, phone, email, role_id"),
        ("payment_methods", "Справочник способов оплаты", "id, name"),
        ("application_statuses", "Справочник статусов заявок", "id, name"),
        ("applications", "Основная бизнес-запись: заявка по варианту", "id, user_id, course_name, start_date, payment_method_id, status_id"),
        ("reviews", "Отзывы пользователей", "id, user_id, text, created_at"),
        ("[ таблица доработки ]", "[ назначение по варианту ]", "[ ключевые поля ]"),
    ], widths=[3.8, 6.0, 6.2])
    add_heading(doc, "2.2 Архитектура Flask + MySQL", 2)
    add_table(doc, ["Уровень", "Компонент", "Назначение"], [
        ("Клиент", "HTML/CSS/JavaScript", "формы, таблицы, запросы fetch к API"),
        ("Сервер", "Flask, backend/app.py", "маршруты, валидация, бизнес-логика, JSON-ответы"),
        ("Данные", "MySQL/MariaDB", "хранение пользователей, заявок, справочников и отзывов"),
        ("Доступ к БД", "PyMySQL", "подключение Flask-приложения к MySQL"),
    ], widths=[3.0, 4.5, 8.5])
    add_heading(doc, "2.3 API-маршруты и структура проекта", 2)
    add_table(doc, ["Метод", "Маршрут", "Назначение"], [
        ("POST", "/api/register", "Регистрация пользователя"),
        ("POST", "/api/login", "Авторизация пользователя"),
        ("GET", "/api/applications/my", "Получение заявок текущего пользователя"),
        ("POST", "/api/applications", "Создание новой заявки"),
        ("GET", "/api/admin/applications", "Получение всех заявок для администратора"),
        ("PATCH", "/api/admin/applications/<id>/status", "Изменение статуса заявки"),
    ], widths=[2.0, 5.8, 8.2])
    add_code_box(doc, "korochki-m1/\n  backend/app.py\n  db/korochki.sql\n  frontend/login.html\n  frontend/register.html\n  frontend/applications.html\n  frontend/create_application.html\n  frontend/admin.html\n  frontend/styles.css")
    doc.add_page_break()

    add_heading(doc, "Этап 3. Реализация регистрации, авторизации и валидации", 1)
    add_heading(doc, "3.1 Регистрация пользователя", 2)
    add_info_box(doc, "Опишите страницу регистрации и серверные проверки: обязательные поля, формат логина, ФИО, телефона, email, уникальность логина и email.")
    add_placeholder(doc, "Рисунок 3 — Страница регистрации")
    doc.add_paragraph("Описание алгоритма регистрации:")
    add_lines(doc, 4)
    add_heading(doc, "3.2 Авторизация и хеширование паролей", 2)
    add_info_box(doc, "Пароль не должен храниться открытым текстом. Укажите, где выполняется хеширование и как сервер проверяет пароль при входе.")
    add_placeholder(doc, "Рисунок 4 — Страница авторизации")
    add_code_box(doc, "# Вставьте фрагмент кода из backend/app.py:\n# - функция pw(password)\n# - маршрут POST /api/login")
    doc.add_page_break()
    add_heading(doc, "3.3 Валидация данных", 2)
    add_table(doc, ["Поле", "Требование", "Где проверяется"], [
        ("Логин", "латиница и цифры, не менее 6 символов", "frontend + backend"),
        ("Пароль", "не менее 8 символов", "frontend + backend"),
        ("ФИО", "кириллица и пробелы", "backend"),
        ("Телефон", "8(XXX)XXX-XX-XX", "frontend + backend"),
        ("Email", "формат электронной почты", "frontend + backend"),
        ("Способ оплаты", "значение из разрешенного списка", "backend"),
        ("Статус заявки", "Новая / Идёт обучение / Обучение завершено", "backend"),
    ], widths=[3.2, 7.2, 5.6])
    doc.add_page_break()

    add_heading(doc, "Этап 4. Реализация заявок, панели администратора и доработки", 1)
    add_heading(doc, "4.1 Создание и просмотр заявок", 2)
    add_placeholder(doc, "Рисунок 5 — Страница создания заявки")
    add_placeholder(doc, "Рисунок 6 — Страница просмотра заявок пользователя")
    add_table(doc, ["Операция", "API / страница", "Описание реализации"], [
        ("CREATE", "POST /api/applications", "создание заявки с начальным статусом Новая"),
        ("READ", "GET /api/applications/my", "загрузка заявок текущего пользователя"),
        ("VALIDATE", "frontend + backend", "проверка даты, курса/услуги и способа оплаты"),
        ("REVIEW", "POST /api/reviews", "добавление отзыва пользователя"),
    ], widths=[2.5, 5.0, 8.5])
    add_heading(doc, "4.2 Панель администратора и статусы", 2)
    add_placeholder(doc, "Рисунок 7 — Панель администратора")
    doc.add_paragraph("панель администратора используется для просмотра всех заявок и изменения их статусов.")
    doc.add_paragraph("Опишите, какие действия доступны администратору и как меняется статус заявки:")
    add_lines(doc, 4)
    add_heading(doc, "4.3 Самостоятельная доработка по варианту", 2)
    doc.add_paragraph("Название модификации:")
    add_lines(doc, 2)
    doc.add_paragraph("Что изменено в базе данных:")
    add_lines(doc, 3)
    doc.add_paragraph("Что изменено в backend/API:")
    add_lines(doc, 3)
    doc.add_paragraph("Что изменено в интерфейсе:")
    add_lines(doc, 3)
    doc.add_paragraph("Как проверить работу модификации:")
    add_lines(doc, 3)
    add_placeholder(doc, "Рисунок 8 — Результат самостоятельной доработки")
    doc.add_page_break()

    add_heading(doc, "Этап 5. Тестирование, Git и оформление результата", 1)
    add_heading(doc, "5.1 Тестовые сценарии", 2)
    add_table(doc, ["№", "Сценарий", "Входные данные", "Ожидаемый результат", "Фактический результат"], [
        ("1", "Регистрация нового пользователя", "[ данные пользователя ]", "пользователь создан", "[ заполнить ]"),
        ("2", "Регистрация с некорректным логином", "[ короткий логин ]", "показана ошибка", "[ заполнить ]"),
        ("3", "Вход с верным паролем", "[ login/password ]", "открыта страница заявок или админ-панель", "[ заполнить ]"),
        ("4", "Вход с неверным паролем", "[ неверный пароль ]", "показана ошибка", "[ заполнить ]"),
        ("5", "Создание заявки", "[ данные заявки ]", "заявка появилась в БД", "[ заполнить ]"),
        ("6", "Просмотр своих заявок", "[ user_id ]", "отображаются только заявки пользователя", "[ заполнить ]"),
        ("7", "Смена статуса администратором", "[ id заявки, статус ]", "статус изменен", "[ заполнить ]"),
        ("8", "Проверка доработки варианта", "[ данные по варианту ]", "доработка работает корректно", "[ заполнить ]"),
    ], widths=[1.0, 4.0, 3.6, 4.1, 3.3])
    add_heading(doc, "5.2 Инструкция запуска", 2)
    doc.add_paragraph("Опишите порядок запуска приложения:")
    add_lines(doc, 5)
    add_code_box(doc, "pip install flask flask-cors pymysql\n# импортировать db/korochki.sql в MySQL\npython backend/app.py\n# открыть http://127.0.0.1:5000/login")
    add_heading(doc, "5.3 Тестовые учетные записи", 2)
    add_table(doc, ["Логин", "Пароль", "Роль", "Назначение"], [
        ("Admin", "KorokNET", "admin", "проверка административных функций"),
        ("testuser", "qazqaz123", "user", "проверка функций пользователя"),
        ("[ новый пользователь ]", "[ пароль ]", "user", "проверка регистрации"),
    ], widths=[3.2, 3.0, 2.4, 7.4])
    add_heading(doc, "5.4 Работа с Git", 2)
    doc.add_paragraph("Ссылка на репозиторий:")
    add_lines(doc, 1)
    doc.add_paragraph("Выполненные коммиты:")
    add_lines(doc, 3)
    doc.add_page_break()

    add_heading(doc, "ЗАКЛЮЧЕНИЕ", 1)
    doc.add_paragraph("Опишите, что было разработано, какие модули реализованы и какие навыки были закреплены:")
    add_lines(doc, 6)
    doc.add_page_break()

    add_heading(doc, "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ", 1)
    add_table(doc, ["№", "Источник"], [
        ("1", "Методические материалы практики ПМ.05"),
        ("2", "Репозиторий OlgaKraven/min.demo.gdrmi-2025"),
        ("3", "Документация Flask"),
        ("4", "Документация MySQL/MariaDB"),
        ("5", "Документация Python"),
        ("6", "Документация Git"),
    ], widths=[1.2, 14.8])
    doc.add_page_break()

    add_heading(doc, "ПРИЛОЖЕНИЕ А. 50 вариантов предметных областей", 1)
    add_info_box(doc, "Выберите номер варианта, укажите предметную область на титульном листе и выполните самостоятельную доработку из таблицы.")
    variants = parse_variants()
    chunk_size = 10
    for index in range(0, len(variants), chunk_size):
        if index:
            doc.add_page_break()
            add_heading(doc, "Приложение А. Продолжение", 2)
        add_table(
            doc,
            ["№", "Предметная область", "Описание системы", "Техническое задание на доработку"],
            variants[index:index + chunk_size],
            widths=[1.0, 3.5, 4.7, 6.8],
            header_fill="D9EAF7",
            font_size=7.5,
        )

    doc.save(OUT)


if __name__ == "__main__":
    build()
    print(OUT)

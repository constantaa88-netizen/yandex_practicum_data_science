# Анализ данных венчурных фондов (SQL)

## Описание проекта

**Цель** – с помощью SQL извлечь аналитическую информацию из базы данных стартапов, инвестиционных раундов, фондов и сделок слияния/поглощения.  

Задачи охватывают:

- фильтрацию и сортировку;
- агрегацию и группировку;
- оконные функции и условные выражения (`CASE`);
- соединение таблиц (`JOIN`);
- подзапросы и обобщённые табличные выражения (`WITH`);
- обработку дат и строк.

## Технологии

- **СУБД**: PostgreSQL  
- **Инструменты**: SQL (синтаксис PostgreSQL)

## Структура базы данных

![ER-диаграмма](https://github.com/user-attachments/assets/872f7d92-78ea-4fff-8bb9-b74544f39728)

### Основные таблицы

| Таблица       | Содержание                                                                 |
|---------------|----------------------------------------------------------------------------|
| `company`     | Стартапы: название, категория, статус, страна, сумма инвестиций, дата основания и др. |
| `acquisition` | Сделки по покупке компаний: покупатель, цель, сумма, дата, способ оплаты.   |
| `fund`        | Венчурные фонды: название, страна, число инвестированных компаний, раундов. |
| `funding_round` | Раунды финансирования: дата, сумма, тип раунда, флаги первого/последнего раунда.|
| `investment`  | Связь фондов с раундами: какой фонд инвестировал в какой раунд.             |
| `people`      | Сотрудники компаний: имя, фамилия, компания.                                |
| `education`   | Образование сотрудников: учебное заведение, степень, дата выпуска.          |

## Список запросов и их назначение

### Задание 1  
**Вывести все закрытые компании.**  
```sql
SELECT * FROM company WHERE status = 'closed';
```

### Задание 2  
**Сумма привлечённых средств для новостных компаний США, отсортированная по убыванию.**  
```sql
SELECT funding_total FROM company
WHERE category_code = 'news' AND country_code = 'USA'
ORDER BY funding_total DESC;
```

### Задание 3  
**Общая сумма сделок за наличные с 2011 по 2013 год.**  
```sql
SELECT SUM(price_amount) FROM acquisition
WHERE EXTRACT(YEAR FROM acquired_at) BETWEEN 2011 AND 2013
  AND term_code = 'cash';
```

### Задание 4  
**Люди с сетевым именем, начинающимся на 'Silver'.**  
```sql
SELECT first_name, last_name, network_username
FROM people WHERE network_username LIKE 'Silver%';
```

### Задание 5  
**Люди, у которых в имени есть 'money' и фамилия начинается на 'K'.**  
```sql
SELECT * FROM people
WHERE network_username LIKE '%money%' AND last_name LIKE 'K%';
```

### Задание 6  
**Общая сумма инвестиций по странам (убывание).**  
```sql
SELECT country_code, SUM(funding_total)
FROM company GROUP BY country_code
ORDER BY SUM(funding_total) DESC;
```

### Задание 7  
**Даты раундов, где min(raised_amount) > 0 и не равен max(raised_amount).**  
```sql
SELECT CAST(funded_at AS date), MIN(raised_amount), MAX(raised_amount)
FROM funding_round
GROUP BY funded_at
HAVING MIN(raised_amount) > 0 AND MIN(raised_amount) != MAX(raised_amount);
```

### Задание 8  
**Категория активности фонда (high/middle/low).**  
⚠️ Исправлено: для 100 компаний теперь high_activity
```sql
SELECT *,
  CASE
    WHEN invested_companies >= 100 THEN 'high_activity'
    WHEN invested_companies >= 20 THEN 'middle_activity'
    ELSE 'low_activity'
  END AS activity
FROM fund;
```

### Задание 9  
**Среднее число раундов по категориям активности.**  
```sql
WITH funds AS (
  SELECT *,
    CASE
      WHEN invested_companies >= 100 THEN 'high_activity'
      WHEN invested_companies >= 20 THEN 'middle_activity'
      ELSE 'low_activity'
    END AS activity
  FROM fund
)
SELECT activity, ROUND(AVG(investment_rounds))
FROM funds
GROUP BY activity
ORDER BY ROUND(AVG(investment_rounds));
```

### Задание 10  
**Топ-10 стран-инвесторов по среднему числу компаний (фонды 2010–2012).**  
```sql
SELECT country_code,
       MIN(invested_companies), MAX(invested_companies), AVG(invested_companies)
FROM fund
WHERE EXTRACT(YEAR FROM founded_at) BETWEEN 2010 AND 2012
GROUP BY country_code
HAVING MIN(invested_companies) > 0
ORDER BY AVG(invested_companies) DESC, country_code
LIMIT 10;
```

### Задание 11  
**Сотрудники и их учебные заведения.**  
```sql
SELECT p.first_name, p.last_name, e.instituition
FROM people p LEFT JOIN education e ON p.id = e.person_id;
```

### Задание 12  
**Топ-5 компаний по количеству уникальных учебных заведений среди сотрудников.**  
```sql
SELECT c.name, COUNT(DISTINCT e.instituition) AS univ_cnt
FROM company c
JOIN people p ON c.id = p.company_id
LEFT JOIN education e ON p.id = e.person_id
GROUP BY c.name
ORDER BY univ_cnt DESC
LIMIT 5;
```

### Задание 13  
**Уникальные названия закрытых компаний, у которых первый раунд = последнему.**  
```sql
SELECT DISTINCT name FROM company
WHERE status = 'closed'
  AND id IN (SELECT company_id FROM funding_round
             WHERE is_first_round = 1 AND is_last_round = 1);
```

### Задание 14  
**Уникальные ID сотрудников таких компаний.**  
```sql
WITH closed_first_last AS (
  SELECT id FROM company
  WHERE status = 'closed'
    AND id IN (SELECT company_id FROM funding_round
               WHERE is_first_round = 1 AND is_last_round = 1)
)
SELECT DISTINCT p.id
FROM people p JOIN closed_first_last c ON p.company_id = c.id;
```

### Задание 15  
**Пары (сотрудник, учебное заведение) для этих сотрудников.**  
```sql
SELECT DISTINCT e.person_id, e.instituition
FROM education e
WHERE e.person_id IN ( ... ); -- подзапрос из задания 14
```

### Задание 16  
**Количество учебных заведений на каждого такого сотрудника (с дублями).**  
```sql
SELECT e.person_id, COUNT(e.instituition)
FROM education e
WHERE e.person_id IN ( ... )
GROUP BY e.person_id;
```

### Задание 17  
**Среднее количество учебных заведений на сотрудника (все компании из задания 13).**  
```sql
WITH per_person AS ( ... ) -- запрос из задания 16
SELECT AVG(count) FROM per_person;
```

### Задание 18  
**Среднее количество учебных заведений на сотрудника компании Socialnet.**  
```sql
WITH socialnet_people AS (
  SELECT p.id FROM people p JOIN company c ON p.company_id = c.id
  WHERE c.name = 'Socialnet'
),
per_person AS (
  SELECT e.person_id, COUNT(e.instituition)
  FROM education e WHERE e.person_id IN (SELECT id FROM socialnet_people)
  GROUP BY e.person_id
)
SELECT AVG(count) FROM per_person;
```

### Задание 19  
**Фонды, компании и суммы раундов для компаний с >6 milestones и раундами 2012–2013.**  
```sql
SELECT f.name AS fund, c.name AS company, fr.raised_amount AS amount
FROM investment i
JOIN company c ON i.company_id = c.id
JOIN fund f ON i.fund_id = f.id
JOIN funding_round fr ON i.funding_round_id = fr.id
WHERE c.milestones > 6
  AND EXTRACT(YEAR FROM fr.funded_at) BETWEEN 2012 AND 2013;
```

### Задание 20  
**Сделки: покупатель, сумма, целевая компания, её инвестиции, отношение суммы покупки к инвестициям.**  
⚠️ Исправлено деление
```sql
SELECT buyer.name AS buyer,
       ac.price_amount,
       target.name AS target,
       target.funding_total AS invested,
       ROUND(ac.price_amount::NUMERIC / target.funding_total, 0) AS ratio
FROM acquisition ac
JOIN company buyer ON ac.acquiring_company_id = buyer.id
JOIN company target ON ac.acquired_company_id = target.id
WHERE ac.price_amount > 0 AND target.funding_total > 0
ORDER BY ac.price_amount DESC, target.name
LIMIT 10;
```

### Задание 21  
**Социальные компании с раундами 2010–2013 и номером месяца раунда.**  
```sql
SELECT c.name, EXTRACT(MONTH FROM fr.funded_at) AS month
FROM company c
JOIN funding_round fr ON c.id = fr.company_id
WHERE c.category_code = 'social'
  AND fr.raised_amount > 0
  AND EXTRACT(YEAR FROM fr.funded_at) BETWEEN 2010 AND 2013;
```

### Задание 22  
**По месяцам: число уникальных фондов из США, число купленных компаний, общая сумма покупок.**  
```sql
WITH
monthly_acq AS (
  SELECT EXTRACT(MONTH FROM acquired_at) AS month,
         COUNT(*) AS acquisitions,
         SUM(price_amount) AS total_price
  FROM acquisition
  WHERE EXTRACT(YEAR FROM acquired_at) BETWEEN 2010 AND 2013
  GROUP BY month
),
monthly_funds AS (
  SELECT EXTRACT(MONTH FROM fr.funded_at) AS month,
         COUNT(DISTINCT f.name) AS distinct_us_funds
  FROM funding_round fr
  LEFT JOIN investment i ON fr.id = i.funding_round_id
  LEFT JOIN fund f ON i.fund_id = f.id
  WHERE EXTRACT(YEAR FROM fr.funded_at) BETWEEN 2010 AND 2013
    AND f.country_code = 'USA'
  GROUP BY month
)
SELECT mf.month, mf.distinct_us_funds,
       ma.acquisitions, ma.total_price
FROM monthly_funds mf
JOIN monthly_acq ma ON mf.month = ma.month;
```

### Задание 23  
**Средняя сумма инвестиций для стран по годам (2011, 2012, 2013).**  
```sql
WITH
inv2011 AS (SELECT country_code, AVG(funding_total) avg2011 FROM company WHERE EXTRACT(YEAR FROM founded_at)=2011 GROUP BY country_code),
inv2012 AS (SELECT country_code, AVG(funding_total) avg2012 FROM company WHERE EXTRACT(YEAR FROM founded_at)=2012 GROUP BY country_code),
inv2013 AS (SELECT country_code, AVG(funding_total) avg2013 FROM company WHERE EXTRACT(YEAR FROM founded_at)=2013 GROUP BY country_code)
SELECT i2011.country_code, avg2011, avg2012, avg2013
FROM inv2011 i2011
JOIN inv2012 i2012 ON i2011.country_code = i2012.country_code
JOIN inv2013 i2013 ON i2011.country_code = i2013.country_code
ORDER BY avg2011 DESC;
```

## Выводы и результаты

- Самые активные страны-инвесторы (по среднему числу компаний) – ... (данные зависят от БД).
- У закрытых компаний, у которых первый раунд оказался последним, сотрудники в среднем окончили ... учебных заведений.
- Суммы сделок, превышающие объём инвестиций в целевую компанию, могут достигать многократных значений.
- Многие запросы используют агрегацию, оконные функции и CASE для категоризации, что позволяет гибко анализировать экосистему стартапов.

## Примечания по улучшению

- В исходных запросах 8 и 9 были несоответствия в границах категорий – исправлено.
- Для задания 20 рекомендуется явное приведение типов для дробного деления.
- Поле instituition (с опечаткой) следует переименовать в institution для соответствия стандартам.
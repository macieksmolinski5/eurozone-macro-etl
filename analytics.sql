create view if not EXISTS eurozone_macro_data_view as
select
    eurozone_macro_data.observation_date,
    eurozone_macro_data.value,
    countries.country_name,
    indicators.indicator_name

FROM eurozone_macro_data
JOIN countries ON eurozone_macro_data.country_code = countries.country_code
JOIN indicators ON eurozone_macro_data.indicator_code = indicators.indicator_code;

select * from eurozone_macro_data_view 

order by eurozone_macro_data_view.observation_date desc limit 20;
--pobierz 20 rekordów z widoku eurozone_macro_data_view posortowanych malejąco według daty obserwacji--

select country_name,indicator_name,
round(avg(value),2) as average_value,
min(value) as min_value,
max(value) as max_value,
count(value) as count_value
from eurozone_macro_data_view
group by country_name,indicator_name
order by indicator_name,average_value desc;

--pobierz średnią, minimalną, maksymalną i liczbę wartości dla każdego kraju i wskaźnika z widoku eurozone_macro_data_view, pogrupowane według nazwy kraju i wskaźnika, posortowane według nazwy wskaźnika i średniej wartości malejąco --

WITH ranked_data AS (
    SELECT
        country_name,
        indicator_name,
        value,
        observation_date,
        ROW_NUMBER() OVER (PARTITION BY country_name, indicator_name ORDER BY value DESC) AS rn
    FROM eurozone_macro_data_view
)
select country_name, indicator_name, value, observation_date FROM ranked_data
WHERE rn = 1 ;


with monthly_changes as (
select country_name, indicator_name, value, observation_date,
lag(value,1) over (partition by country_name, indicator_name order by observation_date ASC) as previous_value,
round (value - lag(value,1) over (partition by country_name, indicator_name order by observation_date ASC),2) as value_difference
from eurozone_macro_data_view
)
select * from monthly_changes
where observation_date >= '2026-01-01' and value_difference > 0
order by country_name, indicator_name, observation_date;
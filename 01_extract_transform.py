import pandas as pd
import io
import requests
import time

requests.packages.urllib3.disable_warnings(
    requests.packages.urllib3.exceptions.InsecureRequestWarning)

request_headers = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,'
        ' like Gecko) Chrome/115.0.0.0 Safari/537.36'
    )
}

countries = {
    "U2": "Eurozone",
    "DE": "Germany",
    "FR": "France",
    "IT": "Italy",
    "ES": "Spain",
}

indicators = {
    "HICP": "https://data-api.ecb.europa.eu/service/data/HICP/M.{country}.N.000000.4D0.ANR?format=csvdata",
    "UNEMPLOYMENT": "https://data-api.ecb.europa.eu/service/data/LFSI/M.{country}.S.UNEHRT.TOTAL0.15_74.T?format=csvdata",
}

all_data = []


def fetch_indicator_data(indicator_code, country_code):
    try:
        request_url = indicators[indicator_code].format(country=country_code)
        response = requests.get(request_url, headers=request_headers)
        response.raise_for_status()
        print('Request successful')
    except requests.exceptions.HTTPError as e:
        print(f'HTTP error occurred: {e}')
        return None
    except requests.exceptions.RequestException as e:
        print(f'Error occurred: {e}')
        return None
    

    df = pd.read_csv(
        io.StringIO(response.text),
        sep=',',
        encoding='utf-8',
        on_bad_lines='skip',
        low_memory=False,
    )

    df = df.rename(columns=lambda x: x.strip())
    df = df[['TIME_PERIOD', 'OBS_VALUE']]
    df = df.rename(columns={'OBS_VALUE': 'value'})
    df = df.rename(columns={'TIME_PERIOD': 'observation_date'})
    df = df[df['observation_date'] >= '2021-01']
    df['value'] = pd.to_numeric(df['value'], errors='coerce')
    df = df.dropna(subset=['observation_date', 'value'])
    df = df.drop_duplicates(subset=['observation_date'], keep='last')
    df = df.sort_values(by='observation_date').reset_index(drop=True)
    df['country_code'] = country_code
    df['indicator_code'] = indicator_code
    df['observation_date'] = pd.to_datetime(df['observation_date'])

    return df
    
def save_to_csv(df, filename):
    try:
        df.to_csv(filename, index=False)
        print(f'Data saved to {filename}')
    except Exception as e:
        print(f'Error saving data to CSV: {e}')


for country_code, country_name in countries.items():
    for indicator_code, url_template in indicators.items():
        df = fetch_indicator_data(indicator_code, country_code)
        time.sleep(1)  # Sleep for 1 second to avoid overwhelming the server
        if df is not None:
            all_data.append(df)
            print(f'Fetched {len(df)} records for {indicator_code} in {country_name}')
        else:
            print(f'Failed to fetch {indicator_code} data for {country_name}')

final_df = pd.concat(all_data, ignore_index=True)
final_df.info()
unique_countries = final_df['country_code'].unique()
print(f'Unique countries in the final dataset: {unique_countries}')
unique_indicators = final_df['indicator_code'].unique()
print(f'Unique indicators in the final dataset: {unique_indicators}')
save_to_csv(final_df, 'eurozone_macro_data.csv')

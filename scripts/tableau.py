"""Rebuild Tableau series from computed tables and check packaged data."""
import csv
import json
import math
import xml.etree.ElementTree as ET
import zipfile
from io import BytesIO

import pandas as pd
from pandas.testing import assert_frame_equal

def verify(source, destination, workbook):
    def table(name):
        return pd.read_csv(source / (name + '.csv'), float_precision='round_trip')

    annual = table('annual_trends')
    monthly = table('monthly_seasonality')
    months = [f'{m:02d} {name}' for m, name in zip(monthly.month, monthly.month_name)]
    lots = table('property_holdout').set_index('historical_group')
    labels = {'Historical top 20%':'1   Top fifth', 'Other previously positive':'2   Other positive',
              'Not inspected in 2022-2024':'3   No inspection', 'Previously inspected, no positives':'4   No positive'}
    zones = table('mitigation_zone_trends')
    zone_labels = [f'{y}   ' + ('Mapped' if g == 'Mapped RMZ districts' else 'Other')
                   for y, g in zip(zones.year, zones.zone_group)]
    model = table('model_performance')
    other = zones.query("year == 2025 and zone_group == 'Other districts'").iloc[0]
    top = table('district_analysis').sort_values(
        ['coverage_aware_score','boro_cd'], ascending=[False,True]).head(10)
    districts = [f'{int(r):02d}   {d}' for r,d in zip(top.coverage_aware_rank, top.District)]
    series = [
        zip(annual.year, annual.total_complaints), zip(annual.year, annual.detection_rate),
        zip(months, monthly.avg_monthly_complaints), zip(months, monthly.detection_rate),
        [(label, lots.loc[group,'detection_rate']) for group,label in labels.items()],
        zip(zone_labels,zones.detection_rate),
        list(zip(model.Model,model['Detection rate'])) + [('Eligible baseline',other.detection_rate)],
        zip(model.Model,model['2025 inspections']),
        zip(districts,top.coverage_aware_score), zip(districts,top.models_selected)]
    destination.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(workbook) as package:
        root = ET.fromstring(package.read(next(f for f in package.namelist() if f.endswith('.twb'))))
        if len(root.find('dashboards')) != 3 or len(root.find('worksheets')) != 17:
            raise ValueError('Unexpected dashboard or worksheet count')
        def embedded(name):
            return package.read('Data/tableau_export/' + name)
        for name in ['district_analysis.csv','borough_analysis.csv']:
            assert_frame_equal(pd.read_csv(source / name), pd.read_csv(BytesIO(embedded(name))),
                               rtol=1e-10, atol=1e-12)
        if json.loads(embedded('district_map.geojson')) != json.loads((source/'district_map.geojson').read_bytes()):
            raise ValueError('Packaged map differs')
        for i, rows in enumerate(series,8):
            filename = f'series_{i}.csv'
            with (destination/filename).open('w',newline='',encoding='utf8') as f:
                writer = csv.writer(f)
                writer.writerow(['segment','amount'])
                writer.writerows(rows)
            actual = list(csv.reader((destination/filename).read_text(encoding='utf8').splitlines()))
            expected = list(csv.reader(embedded(filename).decode('utf8').splitlines()))
            if actual[0] != expected[0] or len(actual) != len(expected):
                raise ValueError(f'{filename} shape differs')
            for (a,x),(b,y) in zip(actual[1:],expected[1:]):
                if a != b or not math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-12):
                    raise ValueError(f'{filename} mismatch at {a}')
    print('Verified 13 embedded data files, 17 worksheets and 3 dashboards.')

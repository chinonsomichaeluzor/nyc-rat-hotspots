"""Optional: derive anonymous aggregate inputs from the project's cleaned files."""
import argparse
import json
import math
from pathlib import Path
import pandas as pd

def prepare(root, dest):
    src = root / 'tableau_data'
    ref = root / 'presentation_data'
    dest.mkdir(exist_ok=True, parents=True)
    def save(frame, name):
        frame.to_csv(dest / (name + '.csv'), index=False, lineterminator='\n')

    complaints = pd.read_csv(src / 'complaints_clean.csv')
    visits = pd.concat([pd.read_csv(src / f'inspections_initial_{y}.csv')
                        for y in range(2022, 2026)], ignore_index=True)
    for frame in (complaints, visits):
        dates = pd.to_datetime(frame.date)
        assert dates.dt.year.eq(frame.year).all() and dates.dt.month.eq(frame.month).all()
        assert not frame.duplicated().any()
    assert complaints.complaint_id.is_unique and visits.rat_found.isin([0, 1]).all()
    borough = {1:'Manhattan', 2:'Bronx', 3:'Brooklyn', 4:'Queens', 5:'Staten Island'}
    conflicts = (complaints.borough != (complaints.boro_cd // 100).map(borough)).sum()
    keys = ['boro_cd', 'year', 'month']
    calls = complaints.groupby(keys).agg(calls=('complaint_id','size'), sightings=('is_rat_sighting','sum'))
    counts = visits.assign(missing=visits.bbl.isna()).groupby(keys).agg(
        visits=('job_id','size'), positives=('rat_found','sum'), missing_bbl=('missing','sum'))
    save(calls.join(counts, how='outer').fillna(0).astype(int).reset_index(), 'district_month')
    dup = visits.job_id.duplicated(keep=False)
    save(pd.DataFrame([dict(treatment=name, visits=len(v), positives=v.rat_found.sum(),
                            borough_conflicts=conflicts) for name,v in [
        ('All records', visits), ('First record per job ID',visits.drop_duplicates('job_id')),
        ('Exclude repeated job IDs',visits[~dup])]]), 'quality')
    # Split ties by the original lot ordering before dropping all identifiers.
    def lots(frame):
        return frame.groupby('bbl').agg(visits=('rat_found','size'),findings=('rat_found','sum'))
    def ranked(frame):
        affected = frame[frame.findings > 0].sort_values(['findings','bbl'],ascending=[False,True]).copy()
        affected['top'] = range(len(affected))
        affected['top'] = affected.top < math.ceil(len(affected)*.2)
        return affected
    full = ranked(lots(visits))
    save(full.groupby(['findings','top']).agg(lots=('visits','size'), visits=('visits','sum')).reset_index(),
         'lot_frequency')
    prior = lots(visits[visits.year < 2025])
    prior['top'] = prior.index.isin(ranked(prior).query('top').index)
    test = lots(visits[visits.year == 2025]).rename(columns={'visits':'test_visits','findings':'test_findings'})
    pooled = prior.join(test, how='outer')
    pooled['findings'] = pooled.findings.fillna(-1).astype(int)
    pooled['top'] = pooled.top.eq(True)
    pooled['tested'] = pooled.test_visits.notna()
    cohorts = pooled.groupby(['findings','top']).agg(lots=('tested','size'),tested=('tested','sum'),
                 visits=('test_visits','sum'),positives=('test_findings','sum')).reset_index()
    save(cohorts.astype({'visits':int,'positives':int}), 'lot_history')
    pop = pd.read_csv(src / 'cd_population_2020.csv')
    save(pop,'population')
    save(pd.read_csv(src / 'rmz_official_summary.csv')[['period_end','initial_inspections','initial_active_rat_signs']],
         'rmz_official_summary')
    names = pd.read_csv(ref / '01_districts.csv')[['boro_cd','District']]
    save(names, 'districts')
    geo = json.loads((ref / '01_district_map.geojson').read_text(encoding='utf8'))
    features = [{'type':'Feature','properties':{'boro_cd':f['properties']['boro_cd']},'geometry':f['geometry']}
                for f in geo['features'] if f['properties']['boro_cd'] in set(pop.boro_cd)]
    assert len(features) == 59
    (dest / 'boundaries.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features},
                                           separators=(',',':')), encoding='utf8')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    parser.add_argument('destination',type=Path)
    args = parser.parse_args()
    prepare(args.project,args.destination)

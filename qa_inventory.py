"""Simple, read-only checks for the SpendOptix sample. Python 3, no dependencies."""
import argparse, csv, math, re
from collections import defaultdict, Counter
from pathlib import Path

def read(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def positive(s):
    try:
        n = float(s)
        return math.isfinite(n) and n > 0
    except (ValueError, TypeError):
        return False

def audit(rows, audience):
    flags = []
    def flag(row, kind, text):
        flags.append((row, kind, text))
    required = ['original_site_or_app','original_platform','original_environment',
                'original_media_type','original_reach_m','original_floor_cpm_inr','original_language']
    operational = ['deal_id','seller_account','measurement_period','geo_coverage','joint_audience_reach_m','last_feed_update']
    groups, exact = defaultdict(list), defaultdict(list)
    allowed = {'device_clean': {'Mobile','CTV','Unspecified','Desktop'},
               'environment_clean': {'App','CTV app','Web (desktop/mobile mixed)','Web'},
               'media_type_clean': {'Display','Video','Video (unverified)'}}
    for r in rows:
        rid = r.get('row','?')
        missing = [k for k in required if not r.get(k,'').strip()]
        if missing: flag(rid,'Missing source',', '.join(missing))
        absent = [k for k in operational if not r.get(k,'').strip()]
        if absent: flag(rid,'Missing planning fields',', '.join(absent))
        for k in ('original_reach_m','original_floor_cpm_inr'):
            if not positive(r.get(k)): flag(rid,'Invalid numeric',k)
        for a,b in [('original_reach_m','reach_m_reported'),('original_floor_cpm_inr','floor_cpm_inr_reported')]:
            if positive(r.get(a)) and positive(r.get(b)) and float(r[a]) != float(r[b]):
                flag(rid,'Changed numeric',f'{a} vs {b}')
            elif positive(r.get(a)) and not positive(r.get(b)):
                flag(rid,'Invalid retained numeric',b)
        for k, values in allowed.items():
            if r.get(k) not in values: flag(rid,'Unexpected label',f'{k}: {r.get(k)}')
        if r.get('original_platform') in {'Mobile OTT','App','Web'}:
            flag(rid,'Mixed taxonomy','Source platform mixes content, surface or device; check device mapping')
        lang = r.get('original_language','')
        if '+' in lang or '\n' in lang or lang.casefold() == 'multilingual':
            flag(rid,'Language label',repr(lang))
        if r.get('device_clean') == 'Unspecified': flag(rid,'Unknown device','Cannot assume mobile')
        if r.get('planning_status') == 'Hold': flag(rid,'Supply hold','Review deal eligibility')
        key = r.get('property_label_clean','').strip().casefold()
        if key: groups[key].append(rid)
        if not missing: exact[tuple(r.get(k,'').strip().casefold() for k in required)].append(rid)
    for key, ids in groups.items():
        if len(ids)>1: flag(','.join(ids),'Potential same property',key+'; may be different placements')
    for key, ids in exact.items():
        if len(ids)>1: flag(','.join(ids),'Repeated source values','Review deal IDs; not confirmed duplicate')
    floors = Counter(float(r['original_floor_cpm_inr']) for r in rows if positive(r.get('original_floor_cpm_inr')))
    for floor, count in floors.items():
        if count > 1: flag('All','Repeated floor',f'INR {floor:g} on {count} rows; not necessarily incorrect')
    sums=defaultdict(list)
    for a in audience:
        key=(a.get('property',''),a.get('dimension',''))
        try:
            v=float(a['percentage'])
            if not math.isfinite(v) or not 0 <= v <= 100: raise ValueError
            sums[key].append(v)
        except (KeyError,ValueError,TypeError): flag(key[0],'Invalid audience percentage',str(a))
    for (prop,dim), vals in sums.items():
        total=sum(vals)
        if not math.isclose(total,100,abs_tol=1e-8): flag(prop,'Audience total',f'{dim}: {total:g}% (check rounding/base)')
    names={r.get('original_site_or_app','').casefold() for r in rows}
    for prop in sorted({a.get('property','') for a in audience}):
        if prop.casefold() not in names: flag(prop,'Unmatched audience','Do not attach to another inventory row')
    return flags

def main():
    base=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inventory',nargs='?',type=Path,default=base/'inventory_clean.csv')
    parser.add_argument('audience',nargs='?',type=Path,default=base/'audience_source.csv')
    parser.add_argument('--out',type=Path,help='Optional CSV output of review flags')
    args=parser.parse_args(); rows=read(args.inventory); flags=audit(rows,read(args.audience))
    print(f'{len(rows)} rows | {len(flags)} review flags (not confirmed errors)')
    for row,kind,detail in flags: print(f'{row} | {kind} | {detail}')
    if args.out:
        with args.out.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f);w.writerow(['row_or_property','check','detail']);w.writerows(flags)
if __name__=='__main__': main()

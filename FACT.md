# Fact sheet (excluded from DataHub sync)
Downloaded 2026-12-23; the source file from 2017 was last updated 2026-12-23 02:10 Singapore time. 993,689 sales in all: 287,196 + 369,651 + 52,203 + 37,153 + 247,486. December 2026 is incomplete (1,522 sales).
Sales at S$1,000,000 or more: 2012 2 (first in 2012-07), 2013 3, 2014 2, 2015 12, 2016 20, 2017 46, 2018 71, 2019 64, 2020 82, 2021 259, 2022 369, 2023 469, 2024 1,035, 2025 1,593, 2026 2,087 to date (8.21% of 25,420, one in 12.2; +31% on all of 2025). Strictly over S$1 million: 37 in 2017, 1,510 in 2025, 1,980 in 2026. 2026 by town: Toa Payoh 333, Queenstown 287, Bukit Merah 234 (854, 41%).
Median, all flats: 1997 290,000; 2002 215,000 (-26%); 2007 250,000; 2008 305,000; 2019 400,000; 2025 628,000 (+57%); 2026 635,000. Last 12 full months (2025-12 to 2026-11): 635,000 on 25,922 sales; 4-room 630,000 on 11,239.
4-room by town, same 12 months: Central Area 1,160,000 (90 sales), Queenstown 1,038,000 (330), Toa Payoh 1,021,000 (428), Jurong West 530,000 (611). Smallest groups: Bukit Timah 20, Marine Parade 37. Median floor area of the 4-room flats sold: 93 square metres.
Ang Mo Kio: lowest all-types median, 520,000; 413 of 903 sales are 3-room (46%, against 23% nationally).

Checked by hand against the source files on 2026-12-23 (not in data/): years of lease left, taken as 99 minus (sale year minus lease start year), median for 2026: 85 for flats at S$1 million or more, 71 for all. 1,931 rows repeat another row in every column; kept, since like flats in one block can sell at one price.
Outside checks: HDB Resale Price Index 203.7 (2025 Q3), 203.6, 203.4, 202.8, 202.5 (2026 Q3), -0.6%: https://data.gov.sg/datasets/d_14f63e595975691e7c24a27ae4c07c79/view . Press counts of 1,594 (ERA, EdgeProp) and 1,598 (99.co) million-dollar flats for 2025, seen in search results only, against 1,593 here. Residents in HDB flats: 75.7% at March 2026 (HDB Key Statistics 2026; residents are citizens and permanent residents).
Exchange rate, ECB reference rates for 2026-12-22: EUR 1 = USD 1.0690 = SGD 1.3909, so S$1 = US$0.7686; S$1 million = US$768,600; S$635,000 = US$488,000.
Basis: data.gov.sg collection 189 says "Prior to March 2012, the data are based on the date of approval for the resale transactions. From March 2012 onwards, the data are based on the date of registration of the resale transactions." That sales near the join could be missing or doubled is our inference.

```
python3 - <<'E'
import csv
R=lambda n:list(csv.DictReader(open(f'data/{n}.csv')))
y={r['year']:r for r in R('by_year')};m=lambda k:float(y[k]['median_price']);k1={k:int(r['sales_1m_or_more']) for k,r in y.items()}
print('total sales',sum(int(r['sales']) for r in y.values()))
print('S$1m or more',{k:v for k,v in k1.items() if v},'share 2026',y['2026']['share_1m_or_more'],'on 2025 %+.0f%%'%(100*(k1['2026']/k1['2025']-1)))
print('first month with one',min(r['month'] for r in R('monthly') if int(r['sales_1m_or_more'])))
print('medians',{k:m(k) for k in('1997','2002','2007','2008','2019','2025','2026')},'97-02 %+.0f%%'%(100*(m('2002')/m('1997')-1)),'19-25 %+.0f%%'%(100*(m('2025')/m('2019')-1)))
print('first year above 1997',[k for k in y if k>'1997' and m(k)>m('1997')][0],'; lowest 1998-2007',min((m(k),k) for k in y if '1997'<k<'2008'))
t=sorted(((int(r['sales_1m_or_more']),r['town']) for r in R('yearly') if r['year']=='2026' and r['flat_type']=='All types' and r['town']!='All towns'),reverse=True);print('2026 by town',t[:3],'top three share %.2f'%(sum(a for a,_ in t[:3])/sum(a for a,_ in t)))
b=R('by_town');print('12 months',b[0])
f=sorted(((float(r['median_price_4_room']),r['town'],r['sales_4_room']) for r in b),reverse=True);print('4-room',f[:4],f[-2:],'fewest',min(int(r['sales_4_room']) for r in b))
print('lowest all types',min((float(r['median_price']),r['town'],r['sales_3_room'],r['sales']) for r in b))
E
```

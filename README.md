More than 2,000 of Singapore's public housing flats sold for S$1 million or more in 2026, with the year not quite over. In 2017 it was 46. The typical flat costs much less: the median resale price is S$635,000, or about US$490,000. This dataset gives median prices and the number of sales by month, town and flat type since 1990.

These are flats built by the Housing & Development Board (HDB), where [about three-quarters](https://www.hdb.gov.sg/-/media/hdb-pulse/reports/annual-reports-and-financial-statements/HDB-KeyStats-2026.pdf) of Singapore's citizens and permanent residents live. The prices are for resales, from one owner to the next. New flats bought from HDB are not included.

Updated monthly, once the month's sales are in (see Upkeep).

## What stands out

- **Million-dollar flats are no longer rare.** S$1 million is about US$770,000. No flat in these records reached that price before 2012. In 2026 about one sale in 12 did, and Toa Payoh, Queenstown and Bukit Merah made up two-fifths of them.
- **Prices overall have stopped rising.** [HDB's own price index](https://data.gov.sg/datasets/d_14f63e595975691e7c24a27ae4c07c79/view) slipped for four quarters in a row to September 2026, by about 0.6% in all. The median here edged up from S$628,000 in 2025 to S$635,000 in 2026. Million-dollar sales still rose by about 30%.
- **Before that came a steep climb.** The median went from S$400,000 in 2019 to S$628,000 in 2025, up by more than half in six years.
- **Prices vary widely by town.** In the year to November 2026 a typical 4-room flat, which has three bedrooms, cost over S$1 million in the Central Area, Queenstown and Toa Payoh. In Jurong West it was S$530,000. Part of the gap is age: the flats sold in Jurong West had far fewer years left on their leases.
- **Prices have fallen before.** The median dropped by about a quarter between 1997 and 2002, and did not pass its 1997 level again until 2008.

## Data

Each file gives the number of sales, the median price, the median price per square metre and the number of sales at S$1 million or more. All prices are in Singapore dollars.

- `data/by_year.csv`: one row per year for all Singapore, with the median for 4-room flats too.
- `data/by_town.csv`: one row per town for the last 12 full months, with medians for 3-, 4- and 5-room flats.
- `data/monthly.csv`: one row per month and flat type.
- `data/yearly.csv`: one row per year, town and flat type.

A "4-room" flat [has three bedrooms](https://www.mynicehome.gov.sg/get-started/hdb-flat-types-classification-guide/). `partial` is `yes` for a month or year that was not over when the data was downloaded. A median is left blank when it rests on fewer than 10 sales.

## Caveats

- **The series changes basis in March 2012.** Up to February 2012 a month means when the sale was approved. From March 2012 it means when the sale was registered. So don't read much into changes across that point, where some sales could also be missing or counted twice.
- **Medians, not averages, and not adjusted.** The median is the middle sale. It is not corrected for inflation, and it shifts with the mix of flats sold. Ang Mo Kio has the lowest median of any town largely because so many of its sales are 3-room flats.
- **These are leases, not freeholds.** HDB flats are [sold on a 99-year lease](https://www.gov.sg/article/a-home-for-everyone-maintaining-the-quality-and-value-of-your-flat), and buyers get what is left of it. The million-dollar flats sold in 2026 typically had about 85 years to run, against about 70 for all flats sold.
- **Some sales are left out.** HDB excludes those that may not reflect the full market price, such as sales between relatives or of part shares.

## Source and licence

Source: Housing & Development Board, [Resale Flat Prices](https://data.gov.sg/collections/189/view), five files on data.gov.sg covering almost a million sales, downloaded on 23 December 2026. The source lists every sale with its block and street. We publish only counts and medians, which are our own calculations. Details of each source file are in [`archive/sources.json`](https://github.com/datasets/singapore-flat-prices/blob/main/archive/sources.json).

Contains information from Resale Flat Prices accessed on 23 December 2026 from the Housing & Development Board, which is made available under the terms of the [Singapore Open Data Licence version 1.0](https://data.gov.sg/open-data-licence). The licence says: "You can use, access, download, copy, distribute, transmit, modify and adapt the datasets, or any derived analyses or applications, whether commercially or non-commercially". In return you must include "a conspicuous notice acknowledging the source of the datasets and including a link to the most recent version of this Licence". DataHub's own layout and documentation are offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/singapore-flat-prices/blob/main/.github/workflows/update.yml) downloads the files on the 5th and 20th of each month and rebuilds the tables. The build stops if the columns change, a month is missing, a new town or flat type appears, or the tables don't add up to the sales read. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).

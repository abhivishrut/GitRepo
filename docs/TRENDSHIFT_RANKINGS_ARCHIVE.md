# Trendshift Rankings Archive

## What this archive contains

This is an archive of Trendshift's third-party Repository of the Day, Week, Month and Year rankings. It is not a GitHub-official awards programme and not Git1's editorial selection.

Source archive: https://github.com/quantavil/trendshift  
Static JSON mirror: https://quantavil.github.io/trendshift/data/  
Trendshift website: https://trendshift.io/

## Verified coverage

| Ranking | Period coverage | Periods | Ranking entries across 16 filters |
|---|---:|---:|---:|
| Daily | 2026-11-11 to 2026-12-15 | 35 | 13,551 |
| Weekly | 2024-01-01 to 2026-12-20 | 155 | 61,999 |
| Monthly | 2024-01-01 to 2026-12-31 | 36 | 14,400 |
| Yearly | 2024-01-01 to 2026-12-31 | 3 | 1,200 |

The 16 filters are All languages plus C, C#, C++, Dart, Go, Java, JavaScript, Kotlin, PHP, Python, Ruby, Rust, Swift, TypeScript and Zig. Each list contains up to 25 ranked repositories.

## Imported counts

- Unique repositories (deduplicated by owner/repository): **12,883**
- Ranking appearances across dates, timeframes and language filters: **91,150**
- Period snapshot files: **229**
- Source ranking files imported: **64**
- AI/ML keyword-discovery candidates: **3,052**
- Ranking rows whose repositories were renamed/deleted and no longer have an owner/repo slug: **30** (preserved in period snapshots, without fabricated repository profiles)
- Existing Git1 catalogue repositories enriched with ranking profile links: **187**

One repository can appear in many time periods and in both the overall and language-specific rankings. Period snapshots preserve every appearance; repository profiles consolidate them.

## API endpoints

- api/v1/trendshift-rankings/index.json â€” source, coverage and counts.
- api/v1/trendshift-rankings/daily/index.json â€” daily period index.
- api/v1/trendshift-rankings/weekly/index.json â€” weekly period index.
- api/v1/trendshift-rankings/monthly/index.json â€” monthly period index.
- api/v1/trendshift-rankings/yearly/index.json â€” yearly period index.
- api/v1/trendshift-rankings/{timeframe}/{period-key}.json â€” one period with available language rankings.
- api/v1/trendshift-rankings/repositories/index.json â€” unique repository catalogue.
- api/v1/trendshift-rankings/repositories/pages/page-NNN.json â€” repository summary pages.
- api/v1/trendshift-rankings/repositories/details/{slug}.json â€” repository profile and all ranking appearances.
- api/v1/trendshift-rankings/ai-machine-learning/index.json â€” AI/ML discovery collection.

## Coverage limitations

- Daily archive only covers 11 November 2026 through 15 December 2026; it is not a full daily archive back to 2024.
- Weekly starts at 2024-W01; monthly starts at 2024-M01; yearly starts in 2024.
- The 2026 weekly, monthly and yearly periods are partial in this capture dated 16 December 2026.
- The previous historical-trending dataset remains separate. It represents third-party GitHub Trending snapshots and must not be relabelled as Repo of the Day/Week/Month/Year rankings.
- Ranking records provide source descriptions, language, tags, score, star/fork snapshots and social mention platforms. Full README, install instructions and all source files are not included for every repository.
- Stars and forks are historical snapshots, not live values. Git1 does not recalculate Trendshift scores.

## AI and Machine Learning

The AI/ML collection is keyword-based discovery across repository names, descriptions and source tags. Candidates are not individually reviewed, so false positives and missed projects are possible. This is separate from the existing Git1 curated AI & Machine Learning category.

## Attribution and licensing caution

The source repository declares AGPL-3.0. That should not automatically be treated as a blanket licence for third-party GitHub names, descriptions, logos, ranking data or Trendshift marks. Trendshift's paid Signal API terms state raw API data is non-redistributable; Git1 imported files from the public static mirror, not from a paid Signal API endpoint. Review the source repository and Trendshift terms before commercial redistribution.

- Source repository: https://github.com/quantavil/trendshift
- Source license: https://github.com/quantavil/trendshift/blob/main/LICENSE
- Trendshift Signal terms: https://trendshift.io/signal

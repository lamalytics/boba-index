# Metrics schema

The data files below are private: they live in the pipeline data folder (`BOBA_PIPELINE_DATA`), never in this repo. Templates: `pipeline/templates/`.

The analyst rejects any metric name not in `metrics_schema.csv`. Add a metric only with the creator, before the review that first uses it.

## `boba_index_metrics_long.csv`
| Column | Rule |
|---|---|
| `snapshot` | Date the number was read, `YYYY-MM-DD` |
| `platform` | `youtube`, `tiktok` or `instagram` |
| `video` | `ep001`, `ep002`, … (must exist in `boba_index_videos.csv`) |
| `metric` | a name from `metrics_schema.csv` for that platform |
| `value` | a number: no `%`, `s`, `K` or commas (`40.8`, not `40.8%`; `1000`, not `1K`) |
| `source` | `studio_read` (read on the page), `screenshot` (creator sent it), `creator_report` (creator typed it), `export` (CSV download), `chart_read` (read off a chart) |

One row per `(snapshot, platform, video, metric)`. A re-read on the same day replaces the row, never duplicates it.

## `boba_index_retention.csv`
`snapshot, platform, video, second, pct_remaining, source`. One row per second read. Off the YouTube retention chart, use `chart_read` and read at least seconds 0, 1, 3, 5, 10, 15, 20, 30 and the end.

## Definitions to watch
- **YouTube views** changed in 2025: a Short's views now count every start and replay. `engaged_views` is the comparable older count. Compare like with like.
- **Stayed to watch** is about the Shorts feed only (shown → stayed vs swiped). It is the clearest hook metric.
- **Average % viewed** depends on length: a 51 s cut and a 30 s cut with the same retention curve show different numbers. Always log `length_s`.
- **Average view duration**: check the platform's own definition once, write the date and the help-page link here, and don't compare across platforms.
- Under 3 episodes, every comparison is a **hint**, never a winner.

Definitions checked: _not yet (reviewer: on the first review, open each platform's help page and add the link and date here)._

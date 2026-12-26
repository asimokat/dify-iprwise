# IPRwise: Trademark, Patent and WIPO Data for Dify

This plugin gives your Dify agents, chatflows and workflows **36 read-only tools** from [IPRwise](https://www.iprwise.com/ai): IP rules of 191 countries with their official sources, filing routes, last days at 12 offices, official trademark fees of 13 offices, WIPO Madrid, Hague and PCT data, WIPO MGS goods and services wording, the Nice Classification 2027 check, EPO and USPTO records, and a directory of IP attorneys.

Other languages: [Simplified Chinese](readme/README_zh_Hans.md) | [Japanese](readme/README_ja_JP.md) | [Korean](readme/README_ko_KR.md)

## Setup

1. Install **IPRwise: Trademark, Patent & WIPO IP** from the Dify Marketplace.
2. Sign in at **https://www.iprwise.com/ai** with a free account and create a personal API key (`iprw_key_...`).
3. In Dify, open **Plugins -> IPRwise -> Authorize** and paste the key. The plugin checks it at once.

## Required API and Credentials

- **Credential:** one IPRwise API key (`iprw_key_...`). It is free. An account has one key at a time: a new key replaces the old one, also where you use it outside Dify.
- **Limits:** 300 calls a day per account, counted from 00:00 UTC. Some tools have a lower limit of their own, for example 20 calls a day for `find_attorneys` and 30 for `madrid_goods_services`.

## Connection Requirements

- Your Dify instance or plugin daemon needs outbound HTTPS (port 443) to `https://www.iprwise.com`.
- The plugin connects to no other address.

## Output

Every tool returns a readable `text` with source links and the full answer as `json`. Four tools also fill output variables that you can select in later workflow nodes:

| Tool | Main variables |
|---|---|
| `ip_deadline` | `earliest_date`, `earliest_date_applies_if`, `deadline_warning`, `possible_last_days`, `period`, `legal_rule` |
| `madrid_refusal_pack` | the same deadline variables, `office_rule`, `goods_check`, `refusal_notice_url`, `attorney_directory_url` |
| `official_fees` | `fees`, `madrid_total_chf`, `madrid_fees_chf`, `table_checked_on` |
| `nice_2027_check` | `summary`, `results`, `changed_terms`, `not_found_terms` |

A variable without a value is an empty text or an empty list. `madrid_total_chf` is missing when you do not ask for the Madrid route.

If a call fails, the tool raises an error, so a workflow can retry or take its error branch. When the daily limit is used up, the message is `Daily limit reached. It resets at 00:00 UTC.`

## Last Days of Madrid Refusals

The last day to answer a provisional refusal depends on the office, on the date the period runs from, and on whether the refusal is based on an opposition. WIPO's register does not show the last point. For that reason:

- The text starts with the earliest last day and its condition. A later day follows only with its own condition. `possible_last_days` lists them in the same order.
- If a shorter period is possible but its last day is not known, for example after an opposition in the United States, the text starts with a warning and `earliest_date` stays empty. Show `deadline_warning` next to any day you use.
- `(estimate)` means that the exact start of the period is not known, for example the date on the office's letter. The real last day can then be earlier.
- In `ip_deadline`, leave `start_date_type` and `refusal_basis` empty if you do not know them. If you know that the office refused on its own examination, choose `ex_officio`; `earliest_date` is then filled.
- If you give `madrid_refusal_pack` both a registration number and a notification date, it sends two requests, because the date may belong to another refusal than the one in WIPO's register. The text lists the days from both, earliest first, and says for each what it is counted from. This uses two calls. If the second request fails, the text says so first and `earliest_date` stays empty.
- A date that is still to come may have the wrong year. The text then starts with a warning, and for a Madrid refusal `earliest_date` stays empty.
- Name the refusing `office` together with a notification date. Without it the tool raises an error: the period depends on the office, and WIPO's register may not show the newest refusal yet.
- If a registration has several open refusals and you name no `office`, the answer covers only one of them. The text then starts with a warning that lists the others, and `earliest_date` stays empty. Ask again for each office.
- While the last day is running somewhere in the world, the text says that it ends by the clock of the office. It says that a day has passed only when the day is over everywhere.
- Always confirm the last day on the official refusal notice.

## Lists as Input

- **Goods and services** (`terms`, `refused_terms`): one term per line, or separate terms with semicolons. A comma stays inside a term: `computer software, recorded; umbrellas` is two terms.
- **Codes and countries** (`offices`, `classes`, `countries`, `vienna_codes`): separate them with commas, semicolons or new lines.
- A JSON array works everywhere.

## Upgrading from 1.4.1

The 32 tools of version 1.4.1 keep their names and inputs. Four changes can affect workflows you already have:

- **Goods and services lists:** a comma no longer separates terms. Separate them with semicolons or new lines.
- **Errors:** a failed call now stops the node with an error. Version 1.4.1 returned the error message as if it were an answer.
- **Yes or no inputs:** the text `false` now means no, and a text that is neither yes nor no is an error. Version 1.4.1 read every text as yes.
- **`json` of `ip_deadline`:** it starts with the output variables and no longer contains `structuredContent`, because that part shows a day without its condition.

## Usage Examples

- **Filing plan for several countries:** `filing_routes` (`countries`: `US, EM, JP, KR, VN`), then `country_ip_facts` for each country, `official_fees` (`offices`: `US, EM, JP, KR`, `classes`: `3`) and `ip_deadline` (`office`: `USPTO`, `event`: `paris_tm`, `start_date`: `2026-09-01`).
- **Specification in another language:** `madrid_goods_services` with English terms, `language` (`tr`, `zh`, `de`, `fr`, `es`, `jp` for Japanese, `kr` for Korean) and `office` returns WIPO's own wording and shows whether the office accepts it. `nice_2027_check` shows which terms change in 2027.
- **Answer to a Madrid refusal:** `madrid_refusal_pack` with the registration number and the refusing office, then `madrid_office_scorecard` and `find_attorneys` for that office.
- **Patent and trademark records:** `epo_patent_search` and `epo_patent_dossier` for patent families and legal status, `uspto_trademark_status`, `uspto_patent_search` and `uspto_patent_dossier` for U.S. records.

## Complete List of 36 Read-Only Tools

- **Country rules, routes and directory:** `country_ip_facts`, `filing_routes`, `find_attorneys`, `attorney_profile`, `open_tasks`, `ip_news`, `nice_2027_check`
- **Deadlines, fees and invoices:** `ip_deadline`, `official_fees`, `ip_invoice_ledes_audit`
- **European Patent Office:** `epo_patent_search`, `epo_patent_dossier`
- **United States Patent and Trademark Office:** `uspto_trademark_status`, `uspto_trademark_proceedings`, `uspto_patent_search`, `uspto_patent_dossier`, `uspto_ids_sb08`
- **WIPO Madrid, Hague and PCT:** `madrid_mark`, `madrid_refusals`, `madrid_refusal_pack`, `madrid_logo_search`, `madrid_office_scorecard`, `madrid_top_representatives`, `goods_services_terms`, `madrid_goods_services`, `competitor_filings`, `brand_expansions`, `non_use_candidates`, `hague_designs`, `pct_national_phase_leads`, `pct_applicant_tracker`
- **Lists for your own office and marks:** `domain_gaps`, `madrid_renewals`, `madrid_office_leads`, `madrid_portfolio`, `mark_watch_matches`

`madrid_logo_search` and the last group are member tools: they show the office of the country in your IPRwise profile, and only the first 10 rows until IPRwise has verified the profile.

## Source, Privacy and Disclaimer

- **Source code of this plugin:** https://github.com/asimokat/dify-iprwise
- **MCP server and skills for other assistants:** https://github.com/asimokat/iprwise-eklenti
- **Privacy:** [PRIVACY.md](PRIVACY.md) and https://www.iprwise.com/privacy
- **Contact:** info@iprwise.com
- **Disclaimer:** The answers are reference information, not legal advice. Confirm last days and legal status on the official register or with a local attorney before you act.

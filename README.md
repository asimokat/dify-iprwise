# IPRwise: Global Trademark, Patent & WIPO IP Intelligence (Dify Tool Plugin)

Connect your Dify Agents, Chatflows, and Workflows to **[IPRwise](https://www.iprwise.com/ai)** with **36 strictly read-only intellectual property tools** covering 191 jurisdictions' national IP laws, international treaty routes, statutory office deadlines, official government trademark filing tariffs, WIPO Madrid/Hague/PCT intelligence, WIPO MGS 24-language official goods and services wording, Nice Classification 2027 checks, European Patent Office (EPO OPS v3.2 / INPADOC) patent family dossiers, United States Patent and Trademark Office (USPTO TSDR, TTAB & Patent File Wrapper) dossiers, and 25,000+ international IP attorneys.

Localized documentation: [Simplified Chinese (`README.zh_Hans.md`)](README.zh_Hans.md) | [Japanese (`README.ja_JP.md`)](README.ja_JP.md) | [Korean (`README.ko_KR.md`)](README.ko_KR.md)

## Setup & Configuration

1. Install **IPRwise: Trademark, Patent & WIPO IP** from the Dify Marketplace.
2. Sign in to **[https://www.iprwise.com/ai](https://www.iprwise.com/ai)** (a free IPRwise account using Google, LinkedIn, Microsoft, or email is sufficient) and generate a **Personal MCP API Key** (`iprw_key_...`).
3. In Dify, open **Plugins -> IPRwise -> Authorize** and paste your `iprw_key_...` credential. The plugin validates the token immediately against `https://www.iprwise.com/api/mcp/tools`.

## Required APIs & Credentials

- **Credential required:** `IPRwise Personal MCP API Key` (`iprw_key_...`), issued at no cost with a free account at `https://www.iprwise.com/ai`.
- **Daily quota:** 300 read-only calls per day per account (resetting at 00:00 UTC), including up to 60 calls/day per live search tool, up to 30 calls/day for `madrid_goods_services` (up to 30 terms per call), and up to 20 calls/day for practitioner directory tools (`find_attorneys`, `attorney_profile`).

## Connection Requirements

- Outbound HTTPS (`443`) network access from your Dify instance or plugin daemon to **`https://www.iprwise.com`**.
- All endpoints are stateless JSON REST endpoints under `https://www.iprwise.com/api/mcp/tools/<tool_name>`.

## Usage Examples (Agent, Chatflow & Workflow)

Each tool outputs both a formatted Markdown report (`text`) with official source URLs and a structured payload (`json`):

- **Multi-country IP filing strategy Agent:** Combine `filing_routes` (`countries`: `"US, EM, JP, KR, VN"`), `country_ip_facts`, `official_fees` (`offices`: `"US, EM, JP, KR"`, `classes`: `3`), `ip_deadline` (`office`: `"USPTO"`, `event`: `"paris_tm"`, `start_date`: `"2026-09-01"`), and `nice_2027_check`.
- **Multilingual trademark specification workflow:** Pass English terms to `madrid_goods_services` with `language` (`"zh"`, `"ja"`, `"ko"`, `"de"`, `"fr"`, `"es"`, `"tr"`, etc.) and `office` (`"US"`, `"JP"`, `"CN"`, `"KR"`, `"EM"`) to retrieve official WIPO MGS translations and office-by-office acceptance flags without LLM translation guesswork.
- **Patent & trademark prosecution workflow:** Query `epo_patent_search` and `epo_patent_dossier` for global INPADOC patent family coverage and legal status, or query `uspto_trademark_status`, `uspto_trademark_proceedings`, `uspto_patent_search`, and `uspto_patent_dossier` for live U.S. federal records.
- **Provisional refusal triage & local counsel shortlisting:** Start with `madrid_refusal_pack` (deadline by the rule of the refusing office, wording check, local agent rules and attorneys), then use `madrid_refusals`, `madrid_office_scorecard`, and `find_attorneys` to widen the search. Reply periods differ by office (15 days in China, 6 months in the United States), so never apply one fixed period.

## Complete List of 36 Read-Only Tools

- **Jurisdiction Rules, Treaties & Directory (7):** `country_ip_facts`, `filing_routes`, `find_attorneys`, `attorney_profile`, `open_tasks`, `ip_news`, `nice_2027_check`
- **Deterministic Calculators & Invoice Audit (3):** `ip_deadline` (12 offices: `CNIPA`, `JPO`, `KIPO`, `USPTO`, `EPO`, `EUIPO`, `TR`, `WIPO`, `UKIPO`, `DPMA`, `CIPO`, `IPAU`), `official_fees` (13 offices + WIPO Madrid CHF total), `ip_invoice_ledes_audit`
- **EPO Open Patent Services v3.2 & INPADOC (2):** `epo_patent_search`, `epo_patent_dossier`
- **Official USPTO TSDR, TTAB & Patent File Wrapper (5):** `uspto_trademark_status`, `uspto_trademark_proceedings`, `uspto_patent_search`, `uspto_patent_dossier`, `uspto_ids_sb08`
- **WIPO Madrid, Hague & PCT Intelligence (14):** `madrid_mark`, `madrid_refusals`, `madrid_refusal_pack`, `madrid_logo_search`, `madrid_office_scorecard`, `madrid_top_representatives`, `goods_services_terms`, `madrid_goods_services`, `competitor_filings`, `brand_expansions`, `non_use_candidates`, `hague_designs`, `pct_national_phase_leads`, `pct_applicant_tracker`
- **Member Jurisdiction & Brand Watch (5):** `domain_gaps`, `madrid_renewals`, `madrid_office_leads`, `madrid_portfolio`, `mark_watch_matches`

## Source Repository, Privacy & Disclaimer

- **Plugin Source Repository:** https://github.com/asimokat/dify-iprwise
- **Universal MCP & Skills Repository:** https://github.com/asimokat/iprwise-eklenti
- **Privacy Policy:** [PRIVACY.md](PRIVACY.md) and https://www.iprwise.com/privacy
- **Contact & Support:** info@iprwise.com
- **Disclaimer:** All outputs are sourced reference information and do not constitute legal advice. Verify statutory deadlines and active legal status on official registers or with qualified local counsel before acting.

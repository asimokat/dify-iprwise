# Privacy Policy: IPRwise Global IP & WIPO Intelligence (Dify Tool Plugin)

## Data Sent to External Service
When a tool in this plugin is invoked, the plugin transmits only the tool parameters you or the workflow provide (such as a two-letter country code, Nice class number, patent publication number, trademark serial number, goods and services terms, or the invoice amounts and references entered for an invoice audit) over HTTPS to `https://www.iprwise.com/api/mcp/tools/<tool_name>`, authenticated with your personal IPRwise API key (`iprw_key_...`) in the `Authorization` header. No other Dify workspace data, chat history, or unrelated credentials are collected or transmitted.

## Data Collection, Logging, and Storage
- **No query-text retention:** IPRwise does not store natural-language prompts or tool argument payloads in server logs.
- **Minimal operational logging:** For quota accounting and service security, IPRwise logs only the tool identifier, execution duration, response byte count, error status flag, client identifier (`iprwise-dify`), and a shortened account identifier. Daily usage counters (300 read-only calls per day per account, resetting at 00:00 UTC) are retained for up to 12 months and then deleted.
- **Hashed authentication credentials:** Personal API keys (`iprw_key_...`) are stored exclusively as one-way SHA-256 hashes on IPRwise servers and can be revoked at any time by the account holder at `https://www.iprwise.com/ai`.
- **WIPO MGS third-party lookup (`madrid_goods_services`, `madrid_refusal_pack`):** When one of these tools is called with goods and services terms, IPRwise forwards only those terms (without any user identifier) to WIPO's public Madrid Goods & Services Manager (`webaccess.wipo.int`) and caches responses in memory for up to 12 hours.

## Read-Only Scope & Third-Party Sharing
All 36 tools are strictly read-only. No user data is sold or shared with advertisers or data brokers.

## Full Privacy Policy & Contact
- Hosted Privacy Policy (Section 4 — AI Integrations): https://www.iprwise.com/privacy
- Terms of Service: https://www.iprwise.com/terms
- Support & GDPR/KVKK Requests: info@iprwise.com

# Privacy: IPRwise plugin for Dify

## What the plugin sends

When one of its tools runs, the plugin sends the following over HTTPS to `https://www.iprwise.com/api/mcp/tools/<tool>`:

- the inputs of that tool, for example a country, a registration number, a company name, goods and services terms, or the amounts and references of an invoice you want to check
- your IPRwise API key, in the `Authorization` header
- the name and version of the plugin, in the `User-Agent` header (`iprwise-dify/1.6.0`)

It sends one more request in two cases:

- when you save the API key, to check it (`https://www.iprwise.com/api/mcp/tools`)
- when `madrid_refusal_pack` gets both a registration number and a notification date. The two never travel together: the first request has your other inputs without the date, the second one only the office and the date.

The plugin does not read or send your Dify chats, files, workspace data or other credentials. It stores nothing itself.

## What IPRwise keeps

- **Request log:** the tool name, the first characters of your account number, the label you gave the API key (up to 40 characters), the duration, the size of the answer and whether it was an error. The inputs you send are not written to this log. Do not put a client's name in the label.
- **Daily counter:** your account number, the day, and the number of calls per tool and per key label. It enforces the limit of 300 calls a day and is deleted after 12 months.
- **API key:** a SHA-256 hash of the key, its label, and its first and last characters so that you can recognise it. A key stops working 12 months after its last use. You can revoke it at https://www.iprwise.com/ai at any time.
- **Cache:** answers of the outside services below are kept for a short time, together with the search they belong to, so that the same question is not asked twice.

As with every web request, the IP address of your Dify server reaches IPRwise and its hosting companies. The privacy policy below names these companies and says how long security logs are kept.

`domain_gaps`, `madrid_logo_search`, `madrid_office_leads`, `madrid_portfolio`, `madrid_renewals` and `mark_watch_matches` also use the country and the verification status of your IPRwise profile. `mark_watch_matches` uses the watch list you saved on iprwise.com.

## Who else receives data

For some tools IPRwise asks an official service. It sends only the search words or numbers of your call, with IPRwise's own access. Your name, account, API key and IP address are not sent.

| Service | Tools | What is sent | Kept in the cache |
|---|---|---|---|
| European Patent Office, Open Patent Services (`ops.epo.org`) | `epo_patent_search`, `epo_patent_dossier` | Search words, names, classes and dates, or the publication number | 30 minutes (search) to 6 hours (dossier) |
| United States Patent and Trademark Office, Open Data Portal (`api.uspto.gov`) | `uspto_patent_search`, `uspto_patent_dossier`, `uspto_trademark_proceedings` | Search words, names, dates and numbers | 30 minutes to 4 hours |
| United States Patent and Trademark Office, TSDR (`tsdrapi.uspto.gov`) | `uspto_trademark_status` | The serial or registration number | 2 hours |
| WIPO, Madrid Goods & Services Manager (`webaccess.wipo.int`) | `madrid_goods_services`, and `madrid_refusal_pack` when you give refused terms | The goods and services terms, class numbers and the language | Up to 12 hours |

All other tools are answered from IPRwise's own database and files.

All 36 tools only read data. None of them files, changes or deletes anything.

## Contact and full policy

- Privacy policy (section 4 covers AI assistants): https://www.iprwise.com/privacy
- Terms: https://www.iprwise.com/terms
- Questions and data protection requests: info@iprwise.com

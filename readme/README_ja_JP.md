# IPRwise：グローバル商標・特許・WIPO知財インテリジェンス（Dify ツールプラグイン）

Difyのエージェント（Agent）・チャットフロー・ワークフローに **[IPRwise](https://www.iprwise.com/ai)** の **36種の読み取り専用知財ツール** を接続します。世界191法域の知財法規・委任状（POA）要件（公式URL・原文引用付き）、パリ条約・PCT・マドプロ・ハーグ加盟状況、主要12庁（`JPO`・`USPTO`・`EPO`・`EUIPO`・`CNIPA`・`KIPO`・`TR`・`WIPO`等）の閉庁日対応法定期限計算、13庁の商標印紙代＋マドプロCHF試算、WIPO MGS（日本語を含む24言語の公式商品・役務表示と指定官庁受入可否）、ニース国際分類2027年版チェック、EPO OPS（INPADOCパテントファミリー・法的状態）、米国USPTO（TSDR商標・Patent File Wrapper包袋）、および世界25,000名超の海外現地知財専門家検索を提供します。

## セットアップ（Setup）

1. Dify Marketplaceから **IPRwise** をインストールします。
2. **[https://www.iprwise.com/ai](https://www.iprwise.com/ai)** に無料アカウントでサインインし、個人用 MCP APIキー（`iprw_key_...`）を発行します。
3. Difyのプラグイン認証設定に `iprw_key_...` を入力して保存します（無料アカウントで1日300回まで利用可能、UTC 00:00リセット）。

## 接続要件・ソースコード

- **通信先ドメイン：** `https://www.iprwise.com`（HTTPS 443）
- **ソースリポジトリ：** https://github.com/asimokat/dify-iprwise
- **プライバシーポリシー：** [PRIVACY.md](../PRIVACY.md) · https://www.iprwise.com/privacy · 連絡先：`info@iprwise.com`

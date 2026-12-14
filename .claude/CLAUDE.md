# shikumi-co.jp のリポジトリ

- `main` への push がそのまま本番公開になる。push の前に、変更内容を依頼者に見せて確認を取る。
- 編集するのは `_src/build.py`（と `_src/assets/`、`_src/legacy_src/`）だけ。直下のHTMLは生成物なので直接編集しない。
- 手順：`git pull` → `_src/build.py` を編集 → `python3 _src/build.py`（確認用 `_src/preview/`）→ 依頼者が確認 → `PROD=1 python3 _src/build.py` → commit → push。
- 文言とデザインのルールは `.github/README.md` の「文言とデザインのルール」を必ず読んでから直す。迷う点は推測で埋めず、依頼者に質問する。
- このリポジトリは公開設定。顧客の社名、社内の事情、鍵やトークンは書かない。

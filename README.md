# LINE Bot

ユーザーに返すLINE Botです。

## 準備するもの
1. [LINE Developers](https://developers.line.biz/)でチャネルを作成
2. `Channel Secret` と `Channel Access Token` を取得
3. サーバーを用意

## セットアップ
### uvを利用する場合
```bash
uv sync
```

## 実行方法

main.py 内の YOUR_CHANNEL_SECRET と YOUR_CHANNEL_ACCESS_TOKEN を自身のものに書き換えます。

アプリを起動します：
```bash
uv run main.py
```

Webhook URLをLINE Developersの設定画面に登録してください（例: https://your-domain.com/callback）。
import os
import sys
from dotenv import load_dotenv
import json
from flask import Flask, abort, request
from linebot.v3.webhook import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    ReplyMessageRequest,
    TextMessage
)
from linebot.v3.webhooks import (
    MessageEvent,
    TextMessageContent
)

load_dotenv()

app = Flask(__name__)

REPLIED_FILE = "replied.json"


def load_replied_ids():
    if not os.path.exists(REPLIED_FILE):
        return set()

    with open(REPLIED_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return set(data)
        except:
            return set()


def save_replied_id(event_id):
    ids = load_replied_ids()
    ids.add(event_id)

    with open(REPLIED_FILE, "w", encoding="utf-8") as f:
        json.dump(list(ids), f, ensure_ascii=False, indent=2)

# LINE Developersで取得した値を設定
# 本番環境では環境変数(os.getenv)を利用するのが安全です
CHANNEL_SECRET = os.getenv('LINE_CHANNEL_SECRET')
CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')

if not CHANNEL_SECRET or not CHANNEL_ACCESS_TOKEN:
    print(".envファイルでLINEのトークンが設定されていません。")
    sys.exit(1)

handler = WebhookHandler(CHANNEL_SECRET)
configuration = Configuration(access_token=CHANNEL_ACCESS_TOKEN)

@app.route("/callback", methods=['POST'])
def callback():
    # 署名の検証（LINEプラットフォームからの送信であることを確認）
    signature = request.headers.get('X-Line-Signature', '')
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        app.logger.info("署名検証に失敗しました。トークンを確認してください。")
        abort(400)

    return 'OK'



#@handler.add(MessageEvent, message=TextMessageContent)

@handler.add(MessageEvent)
def handle_message(event):
    event_id = event.webhook_event_id
    replied_ids = load_replied_ids()

    # 既に処理済みならスキップ
    if event_id in replied_ids:
        print("skip duplicated event:", event_id)
        return
    print(event)
    """
    ユーザーからのメッセージを受け取り、じゃんけんで必ず勝つレスポンスを返す
    """
    user_text = event.message.text
    
    # じゃんけんの判定ロジック
    if user_text == 'グー':
        msg = 'パー！私の勝ちです ✋'
    elif user_text == 'チョキ':
        msg = 'グー！私の勝ちです ✊'
    elif user_text == 'パー':
        msg = 'チョキ！私の勝ちです ✌️'
    else:
        msg = '「グー」「チョキ」「パー」のいずれかで挑んできてください！'

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)
        line_bot_api.reply_message_with_http_info(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[TextMessage(text=msg)]
            )
        )
    
    save_replied_id(event_id)

if __name__ == "__main__":
    # 起動時にディレクトリ選択ダイアログを表示（例示的な実装）
    # print(f"Working Directory: {select_directory()}")
    
    port = int(os.getenv("PORT", 32817))
    app.run(host="0.0.0.0", port=port, debug=False)
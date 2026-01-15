# UI要素検出API

FastAPI を用いて、Hugging Face 上の YOLOv11 モデルでスクリーンショットからUI要素を検出するバックエンドです。

## 必要要件
- Python 3.10 以上

## セットアップ
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 環境設定
`.env.example` を複製し `.env` を作成し、必要に応じて内容を変更してください。

主な設定項目:
- `MODEL_REPO_ID`: Hugging FaceのリポジトリID
- `MODEL_FILENAME`: リポジトリ内のモデルファイル名
- `ALLOWED_ORIGINS`: 許可するCORSオリジンのJSONリスト
- `MAX_UPLOAD_SIZE`: アップロード可能な最大ファイルサイズ（バイト単位）
- `UPLOAD_DIR`: アップロードファイルの保存先
- `OUTPUT_DIR`: 出力画像の保存先

## サーバー起動
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## APIインターフェース
- `POST /api/v1/detect`
  - form-data: `file`（jpg/png）、`conf_threshold`（0.0～1.0、省略時0.25）
- `GET /docs` （OpenAPI UI）
- `GET /health`
- `GET /outputs/<filename>` （生成済画像の取得）

利用例:
```bash
curl -X POST "http://localhost:8000/api/v1/detect" \
  -F "file=@/path/to/image.png" \
  -F "conf_threshold=0.25"
```

## デプロイ時の注意事項
- モデルは初回起動時にHugging Faceからダウンロードされ、Hugging Faceのキャッシュディレクトリに保存されます。初回起動時にはインターネット接続が必要です。キャッシュを永続化する場合は、適切なストレージをマウントしてください。
- ファイルの永続化が必要な場合は、`UPLOAD_DIR` および `OUTPUT_DIR` を永続ボリュームとしてマウントしてください。
- 本番運用時は `ALLOWED_ORIGINS` をフロントエンドのドメインに制限してください。

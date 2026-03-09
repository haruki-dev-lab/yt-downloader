FROM python:3.12-slim

# ffmpeg と Node.js をインストール
RUN apt-get update && apt-get install -y \
    ffmpeg \
    nodejs \
    npm \
    && rm -rf /var/lib/apt/lists/*

# 作業ディレクトリ
WORKDIR /app

# 依存ライブラリをインストール
RUN pip install yt-dlp streamlit

# アプリをコピー
COPY youtube_downloader_gui.py .

# Streamlitのポート
EXPOSE 8501

# 起動
CMD ["streamlit", "run", "youtube_downloader_gui.py", "--server.address=0.0.0.0"]

#!/usr/bin/env python3
"""
YouTube MP4 ダウンローダー (Streamlit GUI版)
著作権フリーのコンテンツ用

インストール:
    pip install yt-dlp streamlit

起動:
    streamlit run youtube_downloader_gui.py
"""

import os
import threading
import queue
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
import streamlit as st
import yt_dlp

# ページ設定
st.set_page_config(
    page_title="YouTube MP4 ダウンローダー",
    page_icon="🎬",
    layout="centered",
)

st.title("🎬 YouTube MP4 ダウンローダー")
st.caption("※ 著作権フリーのコンテンツのみダウンロードしてください")
st.divider()


# ─── セッション初期化 ────────────────────────────────
if "video_info" not in st.session_state:
    st.session_state.video_info = None
if "downloading" not in st.session_state:
    st.session_state.downloading = False
if "progress_queue" not in st.session_state:
    st.session_state.progress_queue = queue.Queue()


# ─── URL クリーニング ─────────────────────────────────
def clean_youtube_url(url: str) -> str:
    """
    YouTubeのURLから不要なパラメータを除去して単体動画URLに変換する
    例: https://youtube.com/watch?v=xxxx&list=RD...&start_radio=1 → https://youtube.com/watch?v=xxxx
    """
    parsed = urlparse(url.strip())

    # youtu.be の短縮URLを展開
    if parsed.netloc == "youtu.be":
        video_id = parsed.path.lstrip("/")
        return f"https://www.youtube.com/watch?v={video_id}"

    # watch?v=... の形式
    if "youtube.com" in parsed.netloc and parsed.path == "/watch":
        params = parse_qs(parsed.query)
        if "v" in params:
            clean_query = urlencode({"v": params["v"][0]})
            return urlunparse(parsed._replace(query=clean_query))

    return url


# ─── 動画情報取得 ────────────────────────────────────
def fetch_video_info(url: str):
    ydl_opts = {"quiet": True, "no_warnings": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        return ydl.extract_info(url, download=False)


# ─── ダウンロード処理（別スレッド） ──────────────────
def run_download(url, output_dir, format_spec, result_queue):
    def progress_hook(d):
        if d["status"] == "downloading":
            pct = d.get("_percent_str", "0%").strip().replace("%", "")
            try:
                pct_float = float(pct) / 100
            except ValueError:
                pct_float = 0.0
            result_queue.put({
                "type": "progress",
                "percent": pct_float,
                "percent_str": d.get("_percent_str", "").strip(),
                "speed": d.get("_speed_str", "-").strip(),
                "eta": d.get("_eta_str", "-").strip(),
            })
        elif d["status"] == "finished":
            result_queue.put({"type": "merging"})

    ydl_opts = {
        "format": format_spec,
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "merge_output_format": "mp4",
        "progress_hooks": [progress_hook],
        "noplaylist": True,
        "continuedl": True,
        "retries": 10,
        "fragment_retries": 10,
        "retry_sleep_functions": {"http": lambda n: 5 * n},
        "quiet": True,
        "no_warnings": True,
    }

    try:
        os.makedirs(output_dir, exist_ok=True)
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        result_queue.put({"type": "done"})
    except Exception as e:
        result_queue.put({"type": "error", "message": str(e)})


# ─── 画質→フォーマット変換 ────────────────────────────
def quality_to_format(quality: str) -> str:
    if quality == "最高画質":
        return "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
    elif quality == "最低画質":
        return "worstvideo[ext=mp4]+worstaudio/worst[ext=mp4]/worst"
    else:
        h = quality.replace("p", "")
        return f"bestvideo[height<={h}][ext=mp4]+bestaudio[ext=m4a]/best[height<={h}][ext=mp4]/best"


# ─── UI ──────────────────────────────────────────────

# URL入力
url = st.text_input("YouTube URL", placeholder="https://www.youtube.com/watch?v=...")

# URLクリーニング & プレビュー
cleaned_url = clean_youtube_url(url) if url else ""
if url and cleaned_url != url:
    st.info(f"🔗 URLを自動整形しました: `{cleaned_url}`")

# 動画情報取得ボタン
if st.button("🔍 動画情報を取得", disabled=not url):
    with st.spinner("情報を取得中..."):
        try:
            st.session_state.video_info = fetch_video_info(cleaned_url)
        except Exception as e:
            st.error(f"情報取得に失敗しました: {e}")
            st.session_state.video_info = None

# 動画情報の表示
info = st.session_state.video_info
if info:
    duration = info.get("duration", 0)
    mins, secs = divmod(duration, 60)
    hours, mins = divmod(mins, 60)
    duration_str = f"{hours}時間{mins}分{secs}秒" if hours else f"{mins}分{secs}秒"

    thumbnail = info.get("thumbnail")
    if thumbnail:
        st.image(thumbnail, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**🎥 タイトル**\n\n{info.get('title', '不明')}")
        st.markdown(f"**📺 チャンネル**\n\n{info.get('uploader', '不明')}")
    with col2:
        st.markdown(f"**⏱ 長さ**\n\n{duration_str}")
        license_str = info.get("license") or "不明"
        st.markdown(f"**📜 ライセンス**\n\n{license_str}")

    st.divider()

    # ダウンロード設定
    col_q, col_d = st.columns(2)
    with col_q:
        quality = st.selectbox(
            "🎬 画質",
            ["最高画質", "1080p", "720p", "480p", "360p", "最低画質"],
        )
    with col_d:
        output_dir = st.text_input("📁 保存先フォルダ", value=os.path.expanduser("~/Downloads"))

    # ダウンロードボタン
    if st.button("⬇️ ダウンロード開始", type="primary", disabled=st.session_state.downloading):
        st.session_state.downloading = True
        st.session_state.progress_queue = queue.Queue()

        thread = threading.Thread(
            target=run_download,
            args=(
                cleaned_url,
                output_dir,
                quality_to_format(quality),
                st.session_state.progress_queue,
            ),
            daemon=True,
        )
        thread.start()

        progress_bar = st.progress(0, text="ダウンロード準備中...")
        status_text = st.empty()

        while True:
            try:
                msg = st.session_state.progress_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            if msg["type"] == "progress":
                pct = msg["percent"]
                progress_bar.progress(pct, text=f"ダウンロード中... {msg['percent_str']}")
                status_text.caption(f"速度: {msg['speed']}　残り時間: {msg['eta']}")

            elif msg["type"] == "merging":
                progress_bar.progress(1.0, text="音声・映像を結合中...")
                status_text.empty()

            elif msg["type"] == "done":
                progress_bar.progress(1.0, text="完了！")
                st.success(f"✅ ダウンロード完了！\n保存先: {os.path.abspath(output_dir)}")
                st.session_state.downloading = False
                break

            elif msg["type"] == "error":
                progress_bar.empty()
                st.error(f"❌ エラー: {msg['message']}")
                st.session_state.downloading = False
                break
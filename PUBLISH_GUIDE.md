# Hướng Dẫn Đẩy `speakbox-tts-sdk` Lên GitHub, PyPI & npm (Lấy Backlink DR 90+)

Thư mục `speakbox-tts-sdk` đã được chuẩn bị sẵn đầy đủ mã nguồn cho **GitHub**, **PyPI (`speakbox-tts`)** và **npm (`speakbox-tts`)** với Base URL `https://api.speakbox.io`.

---

## Bước 1: Đẩy lên GitHub Public (`github.com/<user>/speakbox-tts-sdk`)

1. Tạo một repo mới tên **`speakbox-tts-sdk`** (chọn **Public**, không cần khởi tạo README vì đã có sẵn).
2. Ở phần **About** bên phải repo GitHub, điền Website là `https://speakbox.io/` và thêm Topics: `vietnamese-tts`, `text-to-speech`, `voice-cloning`, `srt-subtitles`, `speakbox`, `ai-voice`.
3. Chạy lệnh trong terminal từ thư mục `c:\Users\Admin\Desktop\seo\speakbox-tts-sdk`:

```powershell
git init
git add .
git commit -m "Initial release: SpeakBox TTS & Voice AI SDK (Python & Node.js)"
git branch -M main
git remote add origin https://github.com/Kenne400k/speakbox-tts-sdk.git
git push -u origin main
```

---

## Bước 2: Phát hành gói Python lên PyPI (`pypi.org/project/speakbox-tts/`)

```powershell
cd c:\Users\Admin\Desktop\seo\speakbox-tts-sdk\python
python -m pip install --upgrade build twine
python -m build
python -m twine upload dist/*
```

> Sau khi upload thành công, trang gói `https://pypi.org/project/speakbox-tts/` sẽ tự động hiển thị README và liên kết về `https://speakbox.io/` và `https://speakbox.io/api-docs`.

---

## Bước 3: Phát hành gói Node.js lên npm (`npmjs.com/package/speakbox-tts`)

```powershell
cd c:\Users\Admin\Desktop\seo\speakbox-tts-sdk\node
npm login
npm publish --access public
```

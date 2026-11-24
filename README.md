# Tôm và Vani – bot video 60s (100% miễn phí)

Gemini free (kịch bản) → edge-tts (2 giọng) → PIL + ffmpeg (nhân vật vẽ bằng code, emoji làm đồ vật, phụ đề) → Facebook Reels / YouTube Shorts. Chạy trên GitHub Actions.

## Cài (10 phút)
1. Tạo repo GitHub, đẩy toàn bộ thư mục này lên.
2. Lấy khoá Gemini miễn phí tại aistudio.google.com → Settings › Secrets › Actions: `GEMINI_API_KEY`.
3. (Tuỳ chọn) đăng tự động Facebook: thêm `FB_PAGE_ID`, `FB_PAGE_TOKEN`. Không có thì video nằm ở Artifacts của mỗi lần chạy.
4. Actions › "Tom va Vani daily" › Run workflow. Mỗi ngày 19h tự chạy (sửa cron trong `.github/workflows/daily.yml`).

## Chạy máy
    pip install -r requirements.txt   # cần ffmpeg
    python run.py --demo --fake-tts   # thử không cần mạng
    GEMINI_API_KEY=... python run.py  # tập kế tiếp trong topics.json
    python run.py --topic "Vì sao trời mưa" --age "C (6–7 tuổi)"

## Tuỳ biến
- `topics.json`: ngân hàng chủ đề (30 mục, dễ→khó). Thêm dòng để kéo dài.
- `state/used.json`: nhật ký TV001, TV002… chống trùng (Gemini nhận 25 tiêu đề gần nhất).
- `music/`: bỏ 1 file mp3 nhạc nền miễn phí bản quyền, tự trộn nhỏ.
- `sprites/`: muốn nhân vật đẹp hơn, bỏ PNG theo tên `tom_happy_open.png`, `vani_sad_closed.png`… (5 cảm xúc × open/closed); không có thì dùng hình vẽ code.
- Đổi giọng: `VOICES` trong `render.py`. Nếu edge-tts bị chặn trên GitHub, tự chuyển sang gTTS.
- Đổi model: biến môi trường `GEMINI_MODEL`.

## 3 video/ngày + YouTube
- Lịch: 08:00, 13:00, 19:00 (giờ VN) trong `.github/workflows/daily.yml`. Repo công khai nên Actions miễn phí.
- Trang phục (`*_outfit`) và đồ cầm tay (`*_item`) do Gemini chọn theo chủ đề; thiếu thì tự luân phiên. Danh sách trong `characters.py` (`OUTFITS`, `ITEMS`).
- YouTube Shorts: thêm secret `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` (cách lấy: xem tài liệu dự án). Mặc định đăng ở chế độ riêng tư; muốn đổi thêm secret `YT_PRIVACY` = `unlisted` hoặc `public`.

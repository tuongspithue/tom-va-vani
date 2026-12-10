"""Đăng out/latest.mp4 lên YouTube (Shorts) bằng YouTube Data API v3 — miễn phí.
Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Tuỳ chọn YT_PRIVACY (private|unlisted|public, mặc định public)."""
import json, os, sys, requests

env = os.environ
meta = json.load(open("out/meta.json")); path = "out/latest.mp4"

tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": env["YT_CLIENT_ID"], "client_secret": env["YT_CLIENT_SECRET"],
    "refresh_token": env["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=60)
if not tok.ok:
    sys.exit(f"Lấy access token lỗi {tok.status_code}: {tok.text[:300]}")
H = {"Authorization": f"Bearer {tok.json()['access_token']}"}

tags = [h.lstrip("#") for h in (meta.get("hashtags") or [])][:12] + ["Shorts", "thiếu nhi", "Tôm và Vani"]
desc = (f"📌 Bài học hôm nay: {meta.get('lesson') or meta.get('goal', '')}\n\n{meta.get('description', '')}\n\nGợi ý cho ba mẹ: {meta.get('parent_tip', '')}\n\n"
        + " ".join(meta.get("hashtags") or []) + " #Shorts")
body = {"snippet": {"title": (f'{meta.get("series_label", "")}{" · Tập " + str(meta["ep_no"]) if meta.get("ep_no") else ""} | {meta["title"]}'.strip(" |") + " #Shorts")[:100], "description": desc[:4900], "tags": tags,
                    "categoryId": "27", "defaultLanguage": "vi", "defaultAudioLanguage": "vi"},
        "status": {"privacyStatus": env.get("YT_PRIVACY") or "public", "selfDeclaredMadeForKids": False,
                   "embeddable": True, "publicStatsViewable": True}}
size = os.path.getsize(path)
init = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                     headers={**H, "Content-Type": "application/json; charset=UTF-8",
                              "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                     data=json.dumps(body), timeout=60)
if not init.ok:
    sys.exit(f"Khởi tạo upload lỗi {init.status_code}: {init.text[:400]}")
up = requests.put(init.headers["Location"], data=open(path, "rb"), headers={"Content-Type": "video/mp4"}, timeout=600)
if not up.ok:
    sys.exit(f"Upload lỗi {up.status_code}: {up.text[:400]}")
vid = up.json()["id"]
print("YouTube OK:", vid, up.json().get("status", {}).get("privacyStatus"))
cov = "out/cover.jpg"
if os.path.exists(cov):  # ảnh bìa: cần kênh đã xác minh số điện thoại, lỗi thì bỏ qua
    t = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                      headers={**H, "Content-Type": "image/jpeg"}, data=open(cov, "rb"), timeout=120)
    print("thumbnail:", t.status_code)

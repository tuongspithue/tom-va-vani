"""Đăng out/latest.mp4 lên Facebook Reels của Trang (Graph API, miễn phí).
Cần env: FB_PAGE_ID, FB_PAGE_TOKEN (Page access token có quyền pages_manage_posts, pages_read_engagement)."""
import json, os, sys, requests
V = "v21.0"
pid, tok = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
meta = json.load(open("out/meta.json")); path = "out/latest.mp4"
g = f"https://graph.facebook.com/{V}/{pid}/video_reels"
r = requests.post(g, data={"upload_phase": "start", "access_token": tok}); r.raise_for_status()
vid, url = r.json()["video_id"], r.json()["upload_url"]
size = os.path.getsize(path)
u = requests.post(url, data=open(path, "rb"), headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)})
u.raise_for_status()
f = requests.post(g, data={"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
                           "description": meta["caption"], "access_token": tok})
print(f.status_code, f.text); f.raise_for_status()

"""Đăng out/latest.mp4 lên Facebook Reels VÀ Story của Trang (Graph API, miễn phí).
Cần env: FB_PAGE_ID, FB_PAGE_TOKEN (Page access token có quyền pages_manage_posts, pages_read_engagement).
Reel và Story đăng độc lập: một bên lỗi thì bên kia vẫn đăng; lỗi cuối cùng làm bước báo đỏ để dễ thấy."""
import json, os, sys, requests
V = "v21.0"
pid, tok = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
meta = json.load(open("out/meta.json")); path = "out/latest.mp4"
size = os.path.getsize(path)


def upload(edge, finish_extra):
    g = f"https://graph.facebook.com/{V}/{pid}/{edge}"
    r = requests.post(g, data={"upload_phase": "start", "access_token": tok}, timeout=60); r.raise_for_status()
    vid, url = r.json()["video_id"], r.json()["upload_url"]
    with open(path, "rb") as fh:
        u = requests.post(url, data=fh, headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)}, timeout=600)
    u.raise_for_status()
    f = requests.post(g, data={"upload_phase": "finish", "video_id": vid, "access_token": tok, **finish_extra}, timeout=120)
    print(edge, f.status_code, f.text)
    f.raise_for_status()


errs = []
for edge, extra in (("video_reels", {"video_state": "PUBLISHED", "description": meta["caption"]}),
                    ("video_stories", {})):
    try:
        upload(edge, extra)
    except Exception as e:
        body = getattr(getattr(e, "response", None), "text", "")[:300]
        print(f"LỖI {edge}: {e} {body}"); errs.append(edge)
if errs:
    sys.exit("Lỗi đăng: " + ", ".join(errs))

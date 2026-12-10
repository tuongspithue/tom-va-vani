# Hướng dẫn viết thêm kịch bản cho thư viện Tôm và Vani

Bot đăng 4 video/ngày, mỗi chuyên mục một video, lấy kịch bản theo thứ tự trong `library/<mã>_*.txt`
(dem = BÉ TẬP ĐẾM, chu = BÉ HỌC CHỮ CÁI, kham = BÉ KHÁM PHÁ, ky = BÉ HỌC KỸ NĂNG). Hết thư viện mới gọi Gemini.
Công việc định kỳ: mỗi đêm thêm 20 kịch bản cho một chuyên mục, **nâng độ khó dần** theo `library/GIAO_TRINH.md`.

## Quy trình mỗi lần bổ sung (một chuyên mục)
1. `git pull`. Đếm số kịch bản hiện có: `python3 library/check.py <mã> | wc -l` (đó là số bài đã có).
2. Xem 5-8 kịch bản cuối của chuyên mục (file `<mã>_*.txt` mới nhất) để nắm mức khó đang ở đâu và **không lặp** tình huống, mở đầu, đồ vật.
3. Mở `library/GIAO_TRINH.md`, tìm bài tiếp theo theo số bài đã có, viết 20 bài kế tiếp theo đúng thứ tự giáo trình (khó dần). Hết giáo trình ghi sẵn thì tự đặt tiếp, vẫn khó dần và hợp lứa tuổi.
4. Ghi vào **file mới** `library/<mã>_<YYYYMMDD>.txt` (ngày hôm nay, vd `dem_20261129.txt`). KHÔNG sửa file cũ, KHÔNG đổi thứ tự (bot đếm theo vị trí). Tên file ngày sau luôn đứng sau tên cũ nên thứ tự được giữ.
5. Chạy `python3 library/check.py <mã>` (không dòng nào có `<<<` ngoài ghi chú ít từ chấp nhận được, không lỗi), `python3 library/audit.py <mã>` (sửa các cảnh lời thoại nói đồ vật mà thiếu emoji) và kiểm tra emoji hiển thị: không dùng emoji ghép bằng ký tự nối (ZWJ) như 👩‍⚕️ 👨‍👩‍👧 😮‍💨; dùng emoji đơn.
6. Render thử một bản nhanh: `cp state/used.json /tmp/u.bak; python3 run.py --series <mã> --fake-tts --out /tmp/o; cp /tmp/u.bak state/used.json` để chắc không lỗi (nhớ khôi phục state).
7. Commit + push: email `tuongspithue@users.noreply.github.com`, thêm dòng cuối `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>` và `Claude-Session: <đường dẫn phiên>`. Dùng `git pull --rebase -X theirs` trước khi push (có thể có chuyên mục khác đẩy cùng lúc).
Không chạm vào `state/`, workflow, mã nguồn `.py` (trừ khi thật sự lỗi thư viện).

## Cú pháp file (xem `dem_01.txt` làm mẫu)
```
// dòng chú thích
=== dem 31
title: Tiêu đề ≤45 ký tự, gợi tò mò, nêu vấn đề của tập
cover: Chữ trên ảnh bìa ≤25 ký tự
goal: Mục tiêu giáo dục duy nhất
tip: 1-2 câu gợi ý cha mẹ làm cùng bé
desc: 1-2 câu mô tả bài đăng
age: A            (A = 2–3 tuổi, B = 4–5 tuổi, C = 6–7 tuổi)
look: chef,party|magnifier,flower     (áo Tôm,áo Vani | đồ cầm Tôm,đồ cầm Vani)
tags: #ThẺ1 #ThẺ2
field: Tên lĩnh vực (đúng như trong GIAO_TRINH.md, chỉ dùng cho ky và kham; dem và chu có thể bỏ trống)
mau: Tên mẫu kịch bản (vd Thám tử tìm manh mối)
# hook|bep|🍎x3|||0
V? Ơ! Bánh đâu rồi?
```
- Tiêu đề cảnh: `# phase | bg | props | big | flags | pause`. phase: hook, problem, explore, answer, interact, end.
- Dòng thoại: `T` (Tôm) hoặc `V` (Vani) + ký hiệu cảm xúc + dấu cách + lời. Cảm xúc: `.` vui, `!` hào hứng, `?` ngạc nhiên, `~` suy nghĩ, `-` buồn.
- props: emoji cách nhau bằng dấu cách, hoặc `🍎x3` (3 quả). Tối đa 20.
- big: chữ/số/vần/phép tính hiện thẻ lớn bên trái, tối đa 5 ký tự (`3`, `ă`, `Đ`, `ngh`, `ang`, `2+3`). 1 chữ cái đơn sẽ hiện cả hoa và thường.
- flags: `c` = emoji hiện đúng lúc đọc số + có số nhỏ dưới mỗi vật (chỉ dùng khi đang đếm); `r` = emoji hiện dần, không số (dùng cho chữ cái, khám phá, kỹ năng).
- pause: số giây chờ bé trả lời, chỉ đặt ở cảnh `interact` (4-5 giây). Mỗi kịch bản phải có.
- Các chỉ số `outfit` hợp lệ: default, chef, doctor, explorer, rain, pajama, sport, party. Đồ cầm: magnifier, balloon, wand, flower, book, flag, brush, umbrella (mỗi bé khác nhau).
- bg hợp lệ: vuon, phong_khach, bep, lop_hoc, san_choi, dong_que, bien, phong_ngu, cho_que, troi_mua. Chọn đúng nơi diễn ra câu chuyện, đổi chỗ khác nhau giữa các tập liền kề.
- Dòng bắt đầu bằng `//` là chú thích. Mỗi khối bắt đầu bằng `=== <mã> <số>`.

## Chuẩn nội dung (bắt buộc)
- **Mở đầu là một TÌNH HUỐNG CÓ VẤN ĐỀ** bé nhìn là hiểu (đồ biến mất, làm sai, thiếu, xung đột, sắp hỏng). Câu đầu ≤8 từ, kêu lên hoặc hỏi về vấn đề. Không chào hỏi, không "hôm nay chúng ta học".
- Khung cảnh: hook → problem → explore → answer → interact (có pause) → end. 5-7 cảnh, tổng lời thoại 85-120 từ (video 45-60 giây), mỗi câu ≤12 từ, câu tự nhiên như anh em nói chuyện.
- Một mục tiêu giáo dục; bé được làm (đếm theo, đọc theo, chỉ, chọn) chứ không chỉ nghe. Cảnh `interact` hỏi bé đúng một câu đơn giản, cảnh `end` nêu đáp án.
- Đa dạng hình thức: mỗi chuyên mục xoay vòng nhiều kiểu (đồ vật biến mất, Tôm làm sai Vani sửa, nhiệm vụ khẩn, đi chợ, thám tử, vần điệu, thách đố, chia phần, hộp bí mật, thư từ…). Không để hai kịch bản liền nhau cùng hình thức, cùng nơi chốn, cùng đồ vật.
- **Hình bám sát lời**: emoji trong props phải đúng đồ vật được nhắc trong cảnh; cảnh đếm thì số emoji đủ số đọc (cảnh `c`); cảnh hỏi bé hiện đủ đồ vật nhưng không có `c`.
- Chính xác về kiến thức. Chữ cái: lời thoại viết **âm đọc** (bờ, cờ, dờ, đờ, gờ, hờ, ca, lờ, mờ, nờ, pờ, cu, rờ, sờ, tờ, vờ, xờ, i dài), không viết chữ trơ trọi dễ bị đọc sai. Với vần/tiếng ghép: viết cách đánh vần bằng chữ ("bờ a ba").
- An toàn: không tình huống nguy hiểm bắt chước được, không chê bé, không bắt like/đăng ký, không hỏi thông tin cá nhân, không bạo lực. Giọng ấm áp, tôn trọng, đúng văn hóa Việt Nam.
- Số trong lời thoại viết bằng chữ ("một, hai, ba"), không dùng chữ số, để giọng đọc không vấp.

## Bổ sung bắt buộc: rà soát emoji từng kịch bản
Sau khi viết xong MỖI kịch bản, đọc lại từng cảnh và đối chiếu lời thoại với props:
- Mọi đồ vật, con vật, nhân vật, địa điểm, hành động được nhắc trong lời thoại của cảnh đều phải có emoji tương ứng trong props của cảnh đó (thiếu thì thêm, kể cả cảnh hook, problem, end). Cảnh nói về cảm xúc, thời gian, tiền, an toàn cũng cần emoji minh hoạ (😢 ⏰ 💰 🚦...).
- Emoji phải đúng nghĩa (không dùng 🍎 thay cho quả cam), đa dạng giữa các bài, không lặp bộ emoji của 5 bài liền trước.
- Cảnh đếm/cộng/trừ: số emoji bằng số được đọc; phép cộng trừ nên có hai nhóm emoji khác loại để bé thấy phép tính.
- Chạy `python3 library/audit.py <mã>` và sửa đến khi sạch; sau đó tự đọc lại một lượt lần cuối.

## Bổ sung bắt buộc: đa dạng phong cách, tránh rập khuôn
Trong 20 bài mỗi đợt, không dùng quá 2 bài cùng một khuôn. Luân phiên các phong cách, ví dụ: thám tử tìm manh mối; nhà hàng/đi chợ gọi món; bản tin phóng viên; thi đấu đố vui; kể chuyện cổ tích ngắn; bài hát/vần điệu/đồng dao; trò chơi nhập vai (bác sĩ, đầu bếp, phi hành gia); hộp quà bí mật; thư từ, điện thoại; máy móc trục trặc cần sửa; "Tôm làm sai, Vani sửa"; Vani hỏi "tại sao", Tôm trả lời; hai bé tranh luận rồi cùng thử; leo thang thử thách 3 vòng; ngược đời (cố tình sai để bé bắt lỗi). Mỗi bài đổi bối cảnh (bg), đồ vật, kiểu mở đầu và nhịp thoại (có bài nhiều câu ngắn dồn dập, có bài chậm rãi). Kiểm tra danh sách tiêu đề 20 bài để chắc không trùng ý.

## Bước cuối bắt buộc: cập nhật danh sách tổng
Trước khi commit, chạy `python3 library/catalog.py` để làm mới `library/DANH_SACH_KICH_BAN.md` (liệt kê mọi kịch bản theo chuyên mục: tiêu đề, chủ đề, tuổi, đã đăng hay chưa). Commit kèm file này. Không sửa tay.

## Giới hạn của chương trình (phong cách phải nằm trong giới hạn này)
Chỉ có hai nhân vật Tôm và Vani, 8 bộ áo, 8 đồ cầm, 10 phông nền; mọi thứ khác (phóng viên, điện thoại, nhà hàng, thám tử, bản tin...) thể hiện bằng LỜI THOẠI + emoji trong props (📺 🎤 📞 ✉️ 🔍...) + đổi áo/phông cho hợp. Không có nhân vật phụ, không có chữ chạy ngoài thẻ big, giọng đọc không hát được (đồng dao chỉ đọc có vần). Đã kiểm tra render với thẻ `2+3`, `ngh`, hai loại emoji trong một cảnh, phong cách bản tin/điện thoại: chạy đúng. `audit.py` chỉ nhận ra khoảng 40 từ khoá đồ vật, nên vẫn phải tự đọc lại từng cảnh để thêm emoji.

## Lưu ý quan trọng khi viết tiêu đề cảnh
Thứ tự cột là `# phase|bg|props|big|flags|pause`. Cảnh không có thẻ lớn và không có cờ thì phải viết ĐỦ ba dấu gạch đứng sau props: `# hook|vuon|🐝 🌸|||0` (viết `||0` là sai, bị coi là cờ và kịch bản bị bỏ qua). `check.py` và `loader.py` sẽ báo "thiếu cảnh có pause" khi sai kiểu này. Bắt buộc chạy `python3 -c "import sys;sys.path.insert(0,'.');from library import loader;print({s:len(loader.load(s)) for s in ('dem','chu','kham','ky')})"` trước khi commit và so với số bài mong đợi; nếu thấy dòng "[thư viện] bỏ qua" thì sửa ngay.

## Quy tắc chống trùng lặp
Trước khi viết bài mới, đọc `DANH_SACH_KICH_BAN.md` (cột Tiêu đề, Lĩnh vực, Mục tiêu). Không viết bài có cùng mục tiêu với bài đã có. Chuyên mục `kham` chỉ khám phá thế giới; chuyên mục `ky` chỉ kỹ năng, thói quen, đạo đức, an toàn. Dùng các mẫu: Thám tử tìm manh mối; Thí nghiệm dự đoán; Đố vui ba vòng; Bản tin phóng viên; Tranh luận Tôm sai Vani sửa; Câu chuyện có vần; Chuyến đi nhập vai; Nhà hàng gọi món; Bác sĩ nhập vai; Hành trình bốn bước; Luyện tập thoát hiểm; Kể chuyện từng bước. Độ dài lời thoại 60-115 từ là chấp nhận được (video 28-50 giây); bài tuổi A có thể ngắn.


## Văn phong SINH ĐỘNG (bắt buộc từ 09/12)
- Lời thoại như hai đứa trẻ đang chơi thật: câu RẤT ngắn (3-8 từ), có tiếng kêu/tượng thanh (Ôi! Ùm! Hihi! Oa! Tèn ten! Bụp!), cảm xúc đổi liên tục (ngạc nhiên → thử → ồ ra → reo).
- Câu cửa miệng: Tôm "Để anh thử nhé!"; Vani "Em biết rồi!" hoặc "Tại sao vậy anh?". Chỉ 1-2 lần/tập.
- Cảnh interact: hai bé nhìn bé, mời trả lời to ("Bé nói to lên nào!"). Ký tự cảm xúc quyết định giọng và hiệu ứng: `!` hào hứng (có lấp lánh), `?` ngạc nhiên (tiếng "ồ"), `-` buồn (tiếng "huhu"), `~` nghĩ (giọng chậm).
- Cuối tập có điểm bất ngờ/đùa nhỏ, không kết bằng bài học khô khan.
- KHÔNG viết lời khen sau cảnh interact và lời chào cuối: chương trình tự thêm ("Bé giỏi quá!", "Hẹn gặp lại bé nhé!", vỗ tay, nhạc).
- Âm thanh do chương trình lo (nhạc nền theo chuyên mục, tiếng bụp khi hiện đồ vật, whoosh đổi cảnh, tích tắc lúc chờ bé trả lời).


## So sánh kích thước: hình phải khớp lời (bắt buộc)
- Mọi emoji mặc định vẽ CÙNG cỡ. Lời thoại nói to/nhỏ, cao/thấp, dài/ngắn, nặng/nhẹ thì trong props phải đặt tỉ lệ bằng hậu tố `^`: `🐘^1.9 🐭^0.45` (1.0 = cỡ thường; vật to 1.6–2.0; vật nhỏ 0.4–0.8). Có thể dùng cùng một emoji hai tỉ lệ: `🎁^1.9 🎁^0.8`.
- Không viết "voi to, chuột nhỏ" trên hai emoji bằng nhau. Nếu không muốn đặt tỉ lệ thì bỏ lời so sánh.
- So sánh số lượng thì số emoji hai bên phải khác nhau đúng như lời nói.
- `python3 library/audit.py` báo "SO SÁNH KÍCH THƯỚC" khi cảnh có lời so sánh mà không có tỉ lệ: PHẢI sửa hết trước khi đẩy lên.

- Thán từ cảm xúc: chương trình tự chèn "Ô!", "Oa!", "Woa!", "Ồ!", "Hay ghê!" từ người còn lại sau các câu hào hứng/ngạc nhiên (tối đa 3 lần/tập). Khi viết kịch bản, cứ mở đầu câu bằng thán từ ("Ôi!", "Oa!", "Ồ!") ở những chỗ bất ngờ; không viết thêm thán từ đứng riêng sau câu của bạn kia.
- TIẾNG CƯỜI THẬT (bắt buộc, mỗi kịch bản 2-3 chỗ cười): chương trình tự tạo tiếng cười khúc khích thật (không đọc "ha ha"). Đánh dấu chỗ cười ngay trong lời thoại bằng `[cười]` (người nói bật cười sau câu đó) hoặc `[cười chung]` (cả hai cùng cười, hợp cho cuối tập). Ví dụ: `V! Em gõ thử nha! Tùng! Ối, to quá! [cười]` và `T! Cả nhà thành ban nhạc rồi nè! [cười chung]`. Chỉ đặt sau câu thật sự buồn cười, không đặt máy móc. Nếu kịch bản không có dấu nào chương trình mới tự thêm hai chỗ, nghe sẽ nhạt: hãy tự viết.
- CÂU GÂY CƯỜI: mỗi kịch bản có ít nhất 2 câu hài hước nhẹ, hợp trẻ: nhầm lẫn đáng yêu (đội nồi lên đầu, lấy bàn chải gãi lưng), phóng đại ngộ nghĩnh (kêu cạc cạc như vịt, nhẹ như mèo con), đồ vật biết than ("xe kêu ái ái"), Tôm hấp tấp làm hỏng việc rồi Vani chỉnh. Hài hước phải dẫn đến đúng kiến thức, không chế giễu ai, không cơ thể/xì hơi thô, không nguy hiểm.
- CHỈNH DUYÊN KỊCH BẢN CŨ: ngoài 20 kịch bản mới, mỗi đêm hãy chọn 20 kịch bản CHƯA PHÁT gần nhất của chuyên mục (theo số tập, xem DANH_SACH_KICH_BAN.md) chưa có dấu `[cười]` và viết lại phần thoại cho hài hước hơn, thêm 2-3 dấu `[cười]`/`[cười chung]`, giữ nguyên kiến thức, tiêu đề, header và emoji (chỉ sửa dòng thoại). Chạy lại check.py, audit.py trước khi đẩy.

## Chữ/số lớn và lời "Bài học hôm nay" (bắt buộc kiểm tra)
- Cột `big` của cảnh phải là ĐÚNG chữ/số bài đang học (bài "Chữ C" thì big là `c`, không phải `r`; cột flags `r` = đọc chữ, KHÔNG phải chữ cần hiện). Bài ôn nhiều chữ: để trống `big` ở cảnh liệt kê nhiều chữ.
- Video tự hiện thẻ chữ/số rất lớn kèm nhãn "Chữ C"/"Số 5". `goal` được đăng nguyên văn ở đầu caption và mô tả YouTube dưới dạng "Bài học hôm nay: …", nên `goal` phải nêu rõ học chữ/số nào.

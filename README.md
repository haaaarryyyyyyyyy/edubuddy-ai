# EduBuddy AI — Multi-Agent English Tutor for Underserved Students

> Bài dự thi: **Kaggle x Google — 5-Day AI Agents Intensive Capstone Project**
> Track: **Good For** (giáo dục / xã hội)

## 1. Vấn đề

Học sinh ở vùng nông thôn, vùng khó khăn tại Việt Nam thường không có điều kiện thuê gia sư
tiếng Anh riêng. Các em thiếu môi trường luyện tập thường xuyên: sửa lỗi ngữ pháp, học từ vựng,
và đặc biệt là luyện phản xạ hội thoại — điều mà sách vở khó đáp ứng được.

## 2. Giải pháp

**EduBuddy AI** là một hệ thống **đa tác nhân (multi-agent)** miễn phí, chạy trên trình duyệt,
đóng vai một "lớp học tiếng Anh 1-kèm-1" thu nhỏ:

- Một **Orchestrator Agent** đọc yêu cầu của học sinh và điều phối đến đúng chuyên gia
- Ba **agent chuyên biệt**: Grammar Tutor, Vocab Quiz, Conversation Partner
- Một **Safety Guardrail Agent** kiểm duyệt mọi câu trả lời trước khi hiển thị — quan trọng vì
  người dùng là trẻ em/học sinh

Vì sao cần *agent* thay vì 1 prompt lớn duy nhất? Mỗi kỹ năng (sửa ngữ pháp, ra đề quiz, trò
chuyện) đòi hỏi vai trò, giọng điệu và định dạng đầu ra khác nhau. Tách thành các agent chuyên
biệt giúp mỗi agent làm tốt đúng một việc, dễ kiểm soát chất lượng và dễ mở rộng thêm agent mới
(ví dụ: Agent luyện phát âm) mà không phá vỡ các agent hiện có.

## 3. Kiến trúc

```
Học sinh
   │
   ▼
Orchestrator Agent  (phân loại ý định: grammar / quiz / conversation)
   │
   ├──▶ Grammar Tutor Agent   (sửa lỗi, giải thích ngữ pháp)
   ├──▶ Vocab Quiz Agent      (tạo câu hỏi, chấm điểm từ vựng)
   └──▶ Conversation Agent    (luyện hội thoại, dịch song ngữ)
   │
   ▼
Safety Guardrail Agent  (lọc nội dung không phù hợp trước khi trả lời)
   │
   ▼
Trả lời hiển thị + ghi log tiến độ học tập
```

Toàn bộ được đóng gói trong giao diện chat bằng **Gradio**, mô hình nền là **Google Gemini API**
(`gemini-2.0-flash`).

## 4. Khái niệm được áp dụng (theo yêu cầu capstone)

| Khái niệm | Áp dụng trong project |
|---|---|
| Hệ thống đa tác nhân | 4 agent độc lập, orchestrator điều phối dựa trên phân loại ý định |
| Tính năng bảo mật (Guardrails) | Safety Guardrail Agent kiểm tra mọi output trước khi trả về học sinh |
| Khả năng triển khai | Deploy công khai trên Hugging Face Spaces, không cần đăng nhập |

## 5. Cài đặt và chạy local

```bash
git clone <your-repo-url>
cd edubuddy
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key_here"   # lấy tại https://aistudio.google.com/apikey
python app.py
```

Mở link `http://127.0.0.1:7860` hiện ra trong terminal.

## 6. Deploy công khai (Hugging Face Spaces — miễn phí, không cần login để xem)

1. Tạo tài khoản tại https://huggingface.co (nếu chưa có)
2. Vào **New Space** → chọn SDK **Gradio** → đặt tên (vd: `edubuddy-ai`)
3. Upload 3 file: `app.py`, `requirements.txt`, `README.md` (hoặc `git push` repo lên Space)
4. Vào **Settings → Repository secrets** → thêm secret `GEMINI_API_KEY` với giá trị API key của bạn
   (⚠️ KHÔNG BAO GIỜ hard-code API key trong `app.py`)
5. Space sẽ tự build và cho bạn link công khai dạng:
   `https://huggingface.co/spaces/<username>/edubuddy-ai`
6. Dùng link này làm **Project Link** khi nộp bài trên Kaggle

## 7. Giới hạn hiện tại & hướng phát triển

- Progress log hiện lưu tạm trong bộ nhớ (mất khi restart) — có thể nâng cấp lưu Firestore/SQLite
- Guardrail agent dùng chính Gemini để tự kiểm duyệt — có thể thay bằng Google's Content Safety API
  chuyên dụng để tăng độ tin cậy
- Có thể bổ sung Agent luyện phát âm (dùng Speech-to-Text) trong phiên bản tiếp theo

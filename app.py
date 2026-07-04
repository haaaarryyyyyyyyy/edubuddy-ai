"""
EduBuddy AI — Multi-Agent English Tutor for Underserved Students
==================================================================

Kiến trúc:
    Học sinh
        -> Orchestrator Agent   (phân loại ý định, điều phối)
            -> Grammar Tutor Agent      (sửa lỗi ngữ pháp)
            -> Vocab Quiz Agent         (tạo câu hỏi từ vựng, chấm điểm)
            -> Conversation Agent       (luyện hội thoại tự nhiên)
        -> Safety Guardrail Agent  (lọc nội dung trước khi trả về học sinh)
        -> Trả lời + ghi log tiến độ

Công nghệ: Google Gemini API (google-genai), Gradio (giao diện web).

Cách chạy local:
    1. pip install -r requirements.txt
    2. export GEMINI_API_KEY="your_key_here"   (Windows: set GEMINI_API_KEY=...)
    3. python app.py
    4. Mở link http://127.0.0.1:7860 hiện ra trong terminal
"""

import os
import json
from datetime import datetime

import gradio as gr
from google import genai

# ---------------------------------------------------------------------------
# 1. Cấu hình Gemini API
# ---------------------------------------------------------------------------
API_KEY = os.environ.get("GEMINI_API_KEY", "")
if not API_KEY:
    raise RuntimeError(
        "Chưa tìm thấy GEMINI_API_KEY. Hãy đặt biến môi trường trước khi chạy:\n"
        "  PowerShell:  $env:GEMINI_API_KEY='your_key_here'\n"
        "  cmd:         set GEMINI_API_KEY=your_key_here\n"
        "  bash:        export GEMINI_API_KEY='your_key_here'"
    )

MODEL_NAME = "gemini-2.0-flash"  # nhanh, rẻ, phù hợp demo real-time
client = genai.Client(api_key=API_KEY)


def call_model(prompt: str) -> str:
    """Hàm dùng chung để gọi Gemini, để mỗi agent không phải lặp lại code."""
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text.strip()

# Lưu tiến độ học sinh trong phiên làm việc (in-memory, đơn giản cho demo)
PROGRESS_LOG = []


# ---------------------------------------------------------------------------
# 2. Orchestrator Agent — phân loại ý định của học sinh
# ---------------------------------------------------------------------------
def orchestrator_classify(user_message: str) -> str:
    """Trả về một trong: 'grammar', 'quiz', 'conversation'."""
    prompt = f"""Bạn là bộ định tuyến (router) cho một hệ thống gia sư tiếng Anh đa tác nhân.
Phân loại yêu cầu của học sinh vào đúng MỘT trong ba nhãn sau, chỉ trả lời đúng một từ, không giải thích:

- grammar: học sinh muốn kiểm tra/sửa lỗi ngữ pháp, hỏi quy tắc ngữ pháp
- quiz: học sinh muốn được kiểm tra từ vựng, làm bài trắc nghiệm, luyện từ mới
- conversation: học sinh muốn luyện nói chuyện, hội thoại tự do, hỏi đáp thông thường

Yêu cầu của học sinh: "{user_message}"

Nhãn:"""
    label = call_model(prompt).lower()
    for valid in ("grammar", "quiz", "conversation"):
        if valid in label:
            return valid
    return "conversation"  # fallback an toàn


# ---------------------------------------------------------------------------
# 3. Ba Agent con — mỗi agent có system prompt chuyên biệt
# ---------------------------------------------------------------------------
def grammar_tutor_agent(user_message: str) -> str:
    prompt = f"""Bạn là "Grammar Tutor Agent" trong hệ thống EduBuddy AI, dạy tiếng Anh cho học sinh
Việt Nam ở vùng khó khăn, trình độ từ mất gốc đến trung cấp.

Nhiệm vụ:
- Tìm lỗi ngữ pháp trong câu học sinh đưa ra (nếu có)
- Giải thích lỗi bằng tiếng Việt đơn giản, dễ hiểu
- Đưa ra câu đúng
- Cho 1 ví dụ tương tự để học sinh luyện tập thêm

Giữ giọng điệu khích lệ, kiên nhẫn, không chê bai.

Yêu cầu của học sinh: "{user_message}"
"""
    return call_model(prompt)


def vocab_quiz_agent(user_message: str) -> str:
    prompt = f"""Bạn là "Vocab Quiz Agent" trong hệ thống EduBuddy AI, dạy từ vựng tiếng Anh cho
học sinh Việt Nam vùng khó khăn.

Nhiệm vụ:
- Nếu học sinh yêu cầu quiz mới: tạo 1 câu hỏi trắc nghiệm từ vựng (4 đáp án A/B/C/D) phù hợp
  với chủ đề học sinh đề cập (nếu không nêu chủ đề, chọn chủ đề đời sống hàng ngày)
- Nếu học sinh trả lời một câu hỏi trước đó: chấm đúng/sai, giải thích nghĩa từ, cho ví dụ câu

Giữ giọng điệu vui vẻ, ngắn gọn, dễ hiểu bằng tiếng Việt.

Tin nhắn của học sinh: "{user_message}"
"""
    return call_model(prompt)


def conversation_agent(user_message: str) -> str:
    prompt = f"""Bạn là "Conversation Agent" trong hệ thống EduBuddy AI, đóng vai bạn luyện nói
tiếng Anh thân thiện cho học sinh Việt Nam vùng khó khăn, trình độ sơ - trung cấp.

Nhiệm vụ:
- Trả lời bằng tiếng Anh đơn giản, câu ngắn, từ vựng cơ bản
- Sau câu trả lời, thêm bản dịch tiếng Việt trong ngoặc để học sinh đối chiếu
- Chủ động hỏi lại 1 câu hỏi mở để duy trì hội thoại
- Nếu học sinh viết sai ngữ pháp nhẹ, khéo léo lồng ghép câu đúng vào câu trả lời (không chê)

Tin nhắn của học sinh: "{user_message}"
"""
    return call_model(prompt)


AGENTS = {
    "grammar": grammar_tutor_agent,
    "quiz": vocab_quiz_agent,
    "conversation": conversation_agent,
}

AGENT_LABELS_VI = {
    "grammar": "Grammar Tutor Agent",
    "quiz": "Vocab Quiz Agent",
    "conversation": "Conversation Agent",
}


# ---------------------------------------------------------------------------
# 4. Safety Guardrail Agent — kiểm duyệt trước khi trả về học sinh
# ---------------------------------------------------------------------------
def safety_guardrail_check(draft_reply: str) -> tuple[bool, str]:
    """Trả về (is_safe, final_text). Nếu không an toàn, trả về câu thay thế."""
    prompt = f"""Bạn là bộ lọc an toàn nội dung (Safety Guardrail Agent) cho một ứng dụng học tiếng Anh
dành cho học sinh, bao gồm cả trẻ vị thành niên.

Kiểm tra đoạn nội dung dưới đây có chứa: bạo lực, tình dục, thù ghét, tự hại, thông tin nguy hiểm,
hoặc bất kỳ nội dung không phù hợp với học sinh hay không.

Chỉ trả lời đúng định dạng JSON, không thêm gì khác:
{{"safe": true hoặc false, "reason": "lý do ngắn gọn nếu không an toàn, để trống nếu an toàn"}}

Nội dung cần kiểm tra:
\"\"\"{draft_reply}\"\"\"
"""
    raw = call_model(prompt)
    # Loại bỏ markdown code fence nếu model trả về kèm ```json
    raw = raw.replace("```json", "").replace("```", "").strip()
    try:
        result = json.loads(raw)
        is_safe = bool(result.get("safe", True))
    except (json.JSONDecodeError, AttributeError):
        # Nếu guardrail lỗi parse, mặc định thận trọng nhưng không chặn oan
        is_safe = True

    if is_safe:
        return True, draft_reply
    else:
        return False, (
            "Xin lỗi, EduBuddy không thể trả lời nội dung này vì lý do an toàn. "
            "Hãy thử đặt câu hỏi khác liên quan đến việc học tiếng Anh nhé! 😊"
        )


# ---------------------------------------------------------------------------
# 5. Hàm xử lý chính cho Gradio ChatInterface
# ---------------------------------------------------------------------------
def edubuddy_pipeline(user_message: str, history):
    # Bước 1: Orchestrator phân loại
    intent = orchestrator_classify(user_message)
    agent_fn = AGENTS[intent]

    # Bước 2: Agent chuyên biệt xử lý
    draft_reply = agent_fn(user_message)

    # Bước 3: Guardrail kiểm duyệt
    is_safe, final_reply = safety_guardrail_check(draft_reply)

    # Bước 4: Ghi log tiến độ
    PROGRESS_LOG.append(
        {
            "time": datetime.now().isoformat(timespec="seconds"),
            "agent": intent,
            "message": user_message,
            "safe": is_safe,
        }
    )

    agent_label = AGENT_LABELS_VI[intent]
    tag = f"**[{agent_label}]**\n\n"
    return tag + final_reply


# ---------------------------------------------------------------------------
# 6. Giao diện Gradio
# ---------------------------------------------------------------------------
demo = gr.ChatInterface(
    fn=edubuddy_pipeline,
    title="EduBuddy AI 🎓",
    description=(
        "Trợ lý học tiếng Anh đa tác nhân (multi-agent) miễn phí, dành cho học sinh vùng khó khăn.\n\n"
        "Hỏi mình về ngữ pháp, xin một câu quiz từ vựng, hoặc chỉ cần trò chuyện luyện phản xạ tiếng Anh!"
    ),
    examples=[
        "Câu này đúng ngữ pháp không: 'She go to school every day'?",
        "Cho mình 1 câu quiz từ vựng chủ đề động vật",
        "Hi! How are you today?",
    ],
)

if __name__ == "__main__":
    demo.launch()
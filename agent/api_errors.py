# StudyPilot recovery v2
import httpx2 as httpx
import openai


class IncompleteReply(Exception):
    def __init__(self, reason="empty", stage="chat"):
        self.reason, self.stage = reason, stage
        super().__init__(f"{stage} / {reason}")


def checked_message(response, allow_tools=False, stage="chat"):
    if not response.choices:
        raise IncompleteReply("no_choices", stage)
    choice = response.choices[0]
    msg = choice.message
    reason = choice.finish_reason
    if reason not in ("stop", "tool_calls"):
        raise IncompleteReply(reason or "missing_finish", stage)
    if getattr(msg, "tool_calls", None):
        if allow_tools:
            return msg
        raise IncompleteReply("unexpected_tool", stage)
    if reason != "stop" or not (msg and (msg.content or "").strip()):
        raise IncompleteReply("empty", stage)
    return msg


def error_message(error):

    """Convert technical errors into readable messages."""

    if isinstance(
        error,
        (openai.APITimeoutError, httpx.TimeoutException)
    ):
        return "زمان انتظار تمام شد. دوباره امتحان کن."

    if isinstance(
        error,
        (openai.APIConnectionError, httpx.TransportError)
    ):
        return "ارتباط با سرویس برقرار نشد یا قطع شد. اینترنت رو بررسی کن."

    if isinstance(error, IncompleteReply):
        if error.reason == "missing_evidence":
            return "برای بعضی اسلایدها توضیح مستند نگرفتم. تلاش دوباره در همین چت از موارد باقی‌مانده ادامه می‌ده."
        if error.reason == "content_filter":
            return "سرویس مدل اجازهٔ نمایش این پاسخ رو نداد."
        if error.reason == "length":
            return "مدل به سقف تولید پاسخ رسید. می‌تونی درس رو بخش‌بخش بپرسی."
        if error.stage == "reading":
            return "متن فایل خونده شد، ولی مدل توضیح کامل برنگردوند."
        return "مدل جواب قابل استفاده نداد. سؤالت برای تلاش دوباره حفظ شده."

    if isinstance(error, openai.LengthFinishReasonError):
        return "مدل به سقف تولید پاسخ رسید."

    if isinstance(error, openai.APIStatusError):

        code = error.status_code

        if code >= 500:

            return (
                f"خطای سرور ({code}). "
                "کمی بعد دوباره امتحان کن."
            )

        messages = {
            400: "درخواست نامعتبر بود. تنظیمات مدل و ابزارها رو بررسی کن.",
            401: "کلید Groq پذیرفته نشد. فایل .env رو بررسی کن.",
            403: "دسترسی رد شد. دسترسی حساب و اتصال رو بررسی کن.",
            413: "حجم درخواست زیاده. متن ورودی رو کوتاه‌تر کن.",
            429: "به محدودیت مصرف رسیدی. کمی صبر کن و دوباره امتحان کن."
        }

        return messages.get(
            code,
            f"خطای سرویس ({code})"
        )

    return "خطای غیرمنتظره رخ داد. نوع خطا رو در ترمینال ببین."
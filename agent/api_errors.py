import httpx2 as httpx
import openai


class IncompleteReply(Exception):
    pass


def checked_message(response, allow_tools=False):

    """Reject incomplete model responses."""

    if not response.choices:
        raise IncompleteReply()

    choice = response.choices[0]

    msg = choice.message

    if (
        allow_tools
        and choice.finish_reason == "tool_calls"
        and msg.tool_calls
    ):
        return msg

    if (
        choice.finish_reason != "stop"
        or not (msg.content or "").strip()
    ):
        raise IncompleteReply()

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

    if isinstance(
        error,
        (IncompleteReply, openai.LengthFinishReasonError)
    ):
        return "پاسخ کامل نشد. دوباره امتحان کن یا سؤال رو کوتاه‌تر کن."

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

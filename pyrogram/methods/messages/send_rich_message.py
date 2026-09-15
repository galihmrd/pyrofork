#  Pyrogram - Telegram MTProto API Client Library for Python
#  Rich Messages Bot API extension for PyroTGFork.
#
#  This module intentionally uses Telegram's Bot API over HTTPS.
#  Rich Messages are a Bot API feature and are not MTProto methods.

import asyncio
import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, Optional, Union


class SendRichMessage:
    """Send Telegram Rich Messages from a bot session.

    Rich Messages are exposed as a normal Pyrogram-style method while the
    transport is handled by Telegram's Bot API. This keeps the feature
    separate from ``pyrogram.raw`` because Bot API and MTProto use different
    schemas.

    Exactly one of ``html``, ``markdown``, ``blocks`` or ``rich_message``
    must be supplied.

    Example::

        await app.send_rich_message(
            chat_id,
            html='''
                <h1>🎉 Selamat Datang!</h1>
                <table bordered compact>
                    <tr>
                        <th>Info</th>
                        <th>Status</th>
                    </tr>
                    <tr>
                        <td>👤 Nama</td>
                        <td>TM Support</td>
                    </tr>
                </table>
            '''
        )
    """

    async def send_rich_message(
        self,
        chat_id: Union[int, str],
        html: Optional[str] = None,
        markdown: Optional[str] = None,
        blocks: Optional[list] = None,
        rich_message: Optional[dict] = None,
        media: Optional[list] = None,
        is_rtl: Optional[bool] = None,
        skip_entity_detection: Optional[bool] = None,
        message_thread_id: Optional[int] = None,
        direct_messages_topic_id: Optional[int] = None,
        ephemeral_message_parameters: Optional[dict] = None,
        disable_notification: Optional[bool] = None,
        protect_content: Optional[bool] = None,
        allow_paid_broadcast: Optional[bool] = None,
        message_effect_id: Optional[str] = None,
        suggested_post_parameters: Optional[dict] = None,
        reply_parameters: Optional[dict] = None,
        reply_markup: Optional[dict] = None,
        business_connection_id: Optional[str] = None,
        timeout: float = 30,
    ) -> Dict[str, Any]:
        """Send a Rich Message using Telegram Bot API ``sendRichMessage``.

        Args:
            chat_id: Target chat ID or username.
            html: Rich HTML content.
            markdown: Rich Markdown content.
            blocks: Explicit ``InputRichBlock`` objects.
            rich_message: Complete ``InputRichMessage`` dictionary. This is
                useful when using advanced fields such as ``media``.
            media: Optional ``InputRichMessageMedia`` list. Normally this is
                easiest to pass through ``rich_message``.
            is_rtl: Display the rich message right-to-left.
            skip_entity_detection: Disable automatic entity detection.
            message_thread_id: Forum topic ID.
            direct_messages_topic_id: Direct messages topic ID.
            ephemeral_message_parameters: Ephemeral message settings.
            disable_notification: Send silently.
            protect_content: Protect the message from forwarding/saving.
            allow_paid_broadcast: Allow paid broadcast speed.
            message_effect_id: Message effect identifier.
            suggested_post_parameters: Suggested post parameters.
            reply_parameters: Reply parameters. Accepts the Bot API JSON
                representation.
            reply_markup: Reply markup. Accepts the Bot API JSON
                representation.
            business_connection_id: Business connection identifier.
            timeout: HTTP request timeout in seconds.

        Returns:
            The ``result`` object returned by Telegram Bot API. For
            ``sendRichMessage`` this is normally the sent Message represented
            as a Bot API JSON dictionary.

        Raises:
            ValueError: If the Rich Message content is invalid.
            RuntimeError: If Telegram Bot API returns an error.
        """

        content = [
            html is not None,
            markdown is not None,
            blocks is not None,
            rich_message is not None,
        ]

        if sum(content) != 1:
            raise ValueError(
                "Exactly one of 'html', 'markdown', 'blocks' or "
                "'rich_message' must be specified."
            )

        if rich_message is not None:
            if not isinstance(rich_message, dict):
                raise TypeError("'rich_message' must be a dict.")
            input_rich_message = dict(rich_message)

            # Convenience parameters are merged into the supplied object.
            if media is not None:
                input_rich_message["media"] = media
            if is_rtl is not None:
                input_rich_message["is_rtl"] = is_rtl
            if skip_entity_detection is not None:
                input_rich_message["skip_entity_detection"] = (
                    skip_entity_detection
                )
        else:
            input_rich_message = {}

            if html is not None:
                input_rich_message["html"] = html
            elif markdown is not None:
                input_rich_message["markdown"] = markdown
            else:
                input_rich_message["blocks"] = blocks

            if media is not None:
                input_rich_message["media"] = media
            if is_rtl is not None:
                input_rich_message["is_rtl"] = is_rtl
            if skip_entity_detection is not None:
                input_rich_message["skip_entity_detection"] = (
                    skip_entity_detection
                )

        payload: Dict[str, Any] = {
            "chat_id": chat_id,
            "rich_message": input_rich_message,
        }

        optional = {
            "business_connection_id": business_connection_id,
            "message_thread_id": message_thread_id,
            "direct_messages_topic_id": direct_messages_topic_id,
            "ephemeral_message_parameters": ephemeral_message_parameters,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "allow_paid_broadcast": allow_paid_broadcast,
            "message_effect_id": message_effect_id,
            "suggested_post_parameters": suggested_post_parameters,
            "reply_parameters": reply_parameters,
            "reply_markup": reply_markup,
        }

        payload.update(
            {key: value for key, value in optional.items() if value is not None}
        )

        return await self._bot_api_request(
            method="sendRichMessage",
            payload=payload,
            timeout=timeout,
        )

    async def _bot_api_request(
        self,
        method: str,
        payload: Dict[str, Any],
        timeout: float = 30,
    ) -> Dict[str, Any]:
        """Execute a Bot API request without an external HTTP dependency."""

        bot_token = getattr(self, "bot_token", None)

        if not bot_token:
            raise RuntimeError(
                "send_rich_message() requires a Pyrogram bot session. "
                "Create the Client with bot_token='...'."
            )

        base_url = (
            getattr(self, "bot_api_base_url", None)
            or os.environ.get("PYROGRAM_BOT_API_BASE_URL")
            or "https://api.telegram.org"
        ).rstrip("/")

        url = f"{base_url}/bot{bot_token}/{method}"

        body = json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")

        def request() -> Dict[str, Any]:
            request_object = urllib.request.Request(
                url,
                data=body,
                headers={
                    "Content-Type": "application/json; charset=utf-8",
                    "User-Agent": "PyroTGFork/Telegram-Bot-API",
                },
                method="POST",
            )

            try:
                with urllib.request.urlopen(
                    request_object,
                    timeout=timeout,
                ) as response:
                    raw = response.read()

            except urllib.error.HTTPError as exc:
                raw = exc.read()

                try:
                    result = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    result = {
                        "ok": False,
                        "description": (
                            f"Telegram Bot API returned HTTP {exc.code}"
                        ),
                    }

                raise RuntimeError(
                    result.get(
                        "description",
                        f"Telegram Bot API returned HTTP {exc.code}",
                    )
                ) from exc

            except urllib.error.URLError as exc:
                raise RuntimeError(
                    f"Unable to connect to Telegram Bot API: {exc.reason}"
                ) from exc

            try:
                result = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise RuntimeError(
                    "Telegram Bot API returned an invalid JSON response."
                ) from exc

            if not result.get("ok"):
                raise RuntimeError(
                    result.get(
                        "description",
                        "Telegram Bot API request failed.",
                    )
                )

            return result.get("result")

        return await asyncio.to_thread(request)

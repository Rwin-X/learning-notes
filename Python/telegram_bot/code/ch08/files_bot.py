import csv
import io
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import (
    BufferedInputFile,
    FSInputFile,
    InputMediaPhoto,
    Message,
    URLInputFile,
)
from aiogram.utils.chat_action import ChatActionSender

from common.runner import run

router = Router(name="files")
UPLOAD_DIR = Path("uploads")
MAX_DOWNLOAD = 20 * 1024 * 1024  # getFile limit of the cloud Bot API
ALLOWED = {".pdf", ".txt", ".csv"}


@router.message(Command("report"))
async def report(message: Message) -> None:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "title"])
    writer.writerow([1, "First task"])
    document = BufferedInputFile(buffer.getvalue().encode(), filename="report.csv")
    await message.answer_document(document, caption="Your report")


@router.message(Command("logo"))
async def logo(message: Message, bot: Bot) -> None:
    path = Path("assets/logo.png")
    if not path.is_file():
        await message.answer("Put a file at assets/logo.png first.")
        return
    async with ChatActionSender.upload_photo(bot=bot, chat_id=message.chat.id):
        await message.answer_photo(FSInputFile(path))


@router.message(Command("album"))
async def album(message: Message) -> None:
    urls = [
        "https://picsum.photos/id/10/800/600",
        "https://picsum.photos/id/20/800/600",
    ]
    media = [InputMediaPhoto(media=URLInputFile(url)) for url in urls]
    await message.answer_media_group(media)


@router.message(F.document)
async def save_document(message: Message, bot: Bot) -> None:
    document = message.document
    suffix = Path(document.file_name or "").suffix.lower()
    if suffix not in ALLOWED:
        await message.answer("Only PDF, TXT and CSV files are accepted.")
        return
    if (document.file_size or 0) > MAX_DOWNLOAD:
        await message.answer("The file is larger than 20 MB.")
        return
    UPLOAD_DIR.mkdir(exist_ok=True)
    # Never use the client's file name as a path.
    target = UPLOAD_DIR / f"{document.file_unique_id}{suffix}"
    await bot.download(document, destination=target)
    await message.answer("Saved.")


@router.message(F.photo)
async def send_back(message: Message) -> None:
    # A file_id resends the file without uploading it again.
    await message.answer_photo(message.photo[-1].file_id, caption="Same photo")


@router.message(F.voice)
async def voice(message: Message) -> None:
    await message.answer(f"Voice: {message.voice.duration} seconds")


@router.message(F.video)
async def video(message: Message) -> None:
    await message.answer(f"Video: {message.video.duration} seconds")


if __name__ == "__main__":
    run(router)

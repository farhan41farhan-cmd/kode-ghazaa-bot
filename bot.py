import asyncio
import json
import logging
import os
import threading
from datetime import datetime, timedelta
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

import httpx
import jdatetime

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    Update,
)

from telegram.error import BadRequest, TelegramError

from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


# ---------------- تنظیمات اولیه ----------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

logging.getLogger("httpx").setLevel(logging.WARNING)

TOKEN = os.getenv("BOT_TOKEN", "").strip()
SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()

ADMIN_ID = 2022751165
GROUP_ID = -1004389774687

DATA_FILE = os.getenv("DATA_FILE", "requests.json")

TZ = ZoneInfo("Asia/Tehran")
COOLDOWN = 15

if not TOKEN:
    raise RuntimeError("BOT_TOKEN تنظیم نشده است.")


# ---------------- کاربران از قبل احراز هویت شده ----------------

PRE_VERIFIED_USER_IDS = {
    7594827517, 6161866923, 6771302483, 1391246916,
    7120252179, 5927912295, 7836222001, 978299343,
    5353288599, 657971495, 5835535949, 6543372135,
    8151777470, 6093298995, 6994388972, 1317571780,
    1264345070, 2022751165, 1340565729, 1240411327,
    2118879830, 8915144118, 8738938328, 7729420196,
    1476787682, 5497361720, 7318089951, 5835743385,
    522918913, 937434125, 1407796961, 9078388763,
    6802378228, 5643714988, 1678654655, 7173682763,
    5932482562, 5727822354, 1511072233, 1461126069,
    5882458136, 8122606051, 7468183827, 868581419,
    8821648792, 8706932689, 8931394611, 8294623660,
    8479777892, 7906982364, 8362957817, 6548736530,
    8939468486, 6787610432, 619728265, 902008819,
    8738733398, 7331326121, 172024828, 7147148898,
    8103852169, 7145762745, 8091545739, 5418668780,
    7629326045, 300827321, 1213472115, 7018560045,
    8982077402, 7286664294, 7816621670, 1398908334,
    2097267366, 6018068274, 1605269682, 8081200627,
    8307772084, 7022128018, 6150262700, 8292580493,
    8805655838, 973632982, 5778378885, 546109160,
    7067056421, 5125978909, 7191541874, 6379787802,
    7733152239, 8589829171, 6458872358, 9262245699,
    5308654949, 6873260419, 7853317833, 146918379,
    7251572110, 1892323087, 1784545920, 5525364811,
    8895463188, 5665275641, 2027218559, 618578353,
    8962604561, 2096897699, 5857555549, 7719542934,
    5853341700, 7544808044, 7464516390, 5612088537,
    8920464880, 8122126184, 496070679, 8860226559,
    6979080678, 6999852559, 7297578208, 1887094166,
    859528729, 7706315386, 8810803347, 6369522631,
    5945042208, 8389568723, 1320607858, 8503784918,
    6106511732, 7189109627, 992144595, 1090598686,
    5985167353, 5494704327, 9154246946, 6925634225,
    300190909, 5494910780, 7312560170, 5986180990,
    6363794058, 384481559, 8017846671, 8428148031,
    8928181453, 8863833504, 6862647875, 7465305978,
    1013872200, 8954891685, 6884766762, 5771501111,
    5786088160, 8316906528, 5691963511, 1315038338,
    8332136704, 8768814311, 7842227744, 7554524618,
    2010428363, 7422858975, 932500345, 7949782565,
    6612664934, 5935824043, 1235303439, 6937620825,
    322418979, 8016802327, 5160325649, 7710924160,
    8639387319, 8247974236, 1247185948, 6923089558,
    1398661753, 1080215732, 8984948862, 1745108446,
    8937880199, 1127315716, 7104906413, 8135182663,
    8992760337, 8616226663, 6814989384, 8812083817,
    7561512127, 6849632791, 6800704481, 1118191560,
    7685872552, 6475878799, 1462900307, 6599828737,
    6465606330, 6872437387, 5648298670, 7330168019,
    5401558981, 6471564648, 7754088051, 6264242850,
    2136118259, 8408309341, 1771570153, 6760310789,
    1275421199, 8569335317, 7910620225, 1974779605,
    8251262548, 5801569363, 7394770361, 1310490076,
    6331092168, 1568089259, 6888023556, 515943061,
    1032583115, 1174567101, 8857626867, 7759284640,
    6287235468, 6176777292, 6885977021, 1094250857,
    836270444, 5944503253, 7452485835, 7980652731,
    7292905303, 8515065504, 6148979036, 6558149883,
    7602276834, 660908786, 8314605127, 1264142171,
    6584922038, 1297048367, 8260557082, 9005233018,
    577695535, 8821138192, 5013128008, 9010486834,
    5157294422, 1264384854, 7316117811, 1016995059,
    209689769, 6573468720, 6906799414, 8297017535,
    1991186061, 720640377, 6983543854, 5608096803,
    1179460143, 6047566137, 6482273858, 7080418419,
    1149378774, 8219739249, 5564543574, 7895333941,
    6583636714, 7632219051, 5099947080, 6383775954,
    6181831360, 8950902530, 853393997, 8962237456,
    5949959513, 6951041595, 5550892056, 6072383386,
    1660090760, 849938240, 1035214643, 8091582624,
    5469960781, 6368817955, 6284014451, 9111345769,
    6977003812, 1813306131, 6102440936, 7478435513,
    6714194315, 6016358146, 9058518421, 8334972600,
    6453047811, 6601907446, 7214223829, 6056585682,
    996942666, 8382659707, 5766936449, 5638950765,
    7485383997, 6491514366, 1845073904, 8770543623,
    8520162392,

    # آیدی‌های جدید
    7918218215, 6265867464, 6618056677, 5640345550,
    8558252692, 6506844926, 7249845230, 1333499277,
    7267585709, 6715039856, 8223225319, 6726907533,
    5389193712, 5049164034, 7383163672, 5478483072,
    8280838859, 6860269366, 1413448837, 5113102930,
    1060390152, 5932667488, 8941316843,
}


# ---------------- متن دکمه‌ها ----------------

OPTIONS = {
    "najaf_sell": "🟢 کد ناهار نجف می‌فروشم",
    "najaf_buy": "🔵 کد ناهار نجف می‌خرم",
    "najaf_dinner_sell": "🌙 کد شام نجف می‌فروشم",
    "najaf_dinner_buy": "🌙 کد شام نجف می‌خرم",
    "babayi_sell": "🟠 کد ناهار بابایی می‌فروشم",
    "babayi_buy": "🟣 کد ناهار بابایی می‌خرم",
    "babayi_dinner_sell": "🌙 کد شام بابایی می‌فروشم",
    "babayi_dinner_buy": "🌙 کد شام بابایی می‌خرم",
    "baghi_sell": "🟡 کد ناهار بقیه‌الله می‌فروشم",
    "baghi_buy": "🔵 کد ناهار بقیه‌الله می‌خرم",
    "exchange": "🔄 معاوضه کد غذا",
}

WEEKDAYS = [
    "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه",
    "جمعه", "شنبه", "یکشنبه",
]

MONTHS = [
    "فروردین", "اردیبهشت", "خرداد", "تیر",
    "مرداد", "شهریور", "مهر", "آبان",
    "آذر", "دی", "بهمن", "اسفند",
]


BOT_STATUS = "در حال راه‌اندازی"

TASKS = []
LOCK = threading.Lock()


# ---------------- توابع عمومی ----------------

def now() -> datetime:
    return datetime.now(TZ)


def key(uid, date) -> str:
    return f"{uid}:{date}"


def save():
    with LOCK:
        tmp = DATA_FILE + ".tmp"

        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        os.replace(tmp, DATA_FILE)


def load():
    defaults = {
        "active": {},
        "cooldowns": {},
        "bot_messages": [],
        "panel_message_id": None,
        "panel_created": False,
        "reminder_message_id": None,
        "verified": {},
        "phone_to_user": {},
        "reported": [],
        "report_drafts": {},
        "reports": {},
        "bans": {},
    }

    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            d = json.load(f)

        if not isinstance(d, dict):
            d = {}

    except (OSError, ValueError):
        d = {}

    for k, v in defaults.items():
        d.setdefault(
            k,
            v.copy() if isinstance(v, (dict, list)) else v
        )

    dict_keys = (
        "active",
        "cooldowns",
        "verified",
        "phone_to_user",
        "report_drafts",
        "reports",
        "bans",
    )

    list_keys = (
        "bot_messages",
        "reported",
    )

    for k in dict_keys:
        if not isinstance(d[k], dict):
            d[k] = {}

    for k in list_keys:
        if not isinstance(d[k], list):
            d[k] = []

    for uid in PRE_VERIFIED_USER_IDS:
        d["verified"].setdefault(
            str(uid),
            {
                "phone": "",
                "verified_at": "ثبت‌شده در فهرست ثابت",
                "name": "",
                "username": "",
            },
        )

    if d["panel_message_id"]:
        d["panel_created"] = True

    return d


data = load()


# ---------------- اتصال به Supabase ----------------

def _db_headers():
    return {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
    }


async def db_load_verified():
    if not SUPABASE_URL or not SUPABASE_KEY:
        logging.warning(
            "SUPABASE_URL یا SUPABASE_KEY تنظیم نشده؛ "
            "احراز هویت فقط محلی ذخیره می‌شود."
        )
        return

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            res = await client.get(
                f"{SUPABASE_URL}/rest/v1/verified_users?select=*",
                headers=_db_headers(),
            )

            res.raise_for_status()
            rows = res.json()

        for r in rows:
            uid = str(r["user_id"])
            phone = r.get("phone") or ""

            data["verified"][uid] = {
                "phone": phone,
                "verified_at": r.get("verified_at") or "",
                "name": r.get("name") or "",
                "username": r.get("username") or "",
            }

            if phone:
                data["phone_to_user"][phone] = uid

        save()

        logging.info(
            "تعداد %d کاربر احراز هویت‌شده از دیتابیس بارگذاری شد.",
            len(rows),
        )

    except Exception:
        logging.exception("خطا در بارگذاری کاربران از Supabase")


async def db_save_verified(uid: int, info: dict):
    if not SUPABASE_URL or not SUPABASE_KEY:
        return

    payload = {
        "user_id": int(uid),
        "phone": info.get("phone", ""),
        "name": info.get("name", ""),
        "username": info.get("username", ""),
        "verified_at": info.get("verified_at", ""),
    }

    headers = {
        **_db_headers(),
        "Prefer": "resolution=merge-duplicates",
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            res = await client.post(
                f"{SUPABASE_URL}/rest/v1/verified_users",
                headers=headers,
                json=payload,
            )

            res.raise_for_status()

    except Exception:
        logging.exception("خطا در ذخیره کاربر در Supabase")


# ---------------- احراز هویت ----------------

def is_verified(uid) -> bool:
    return (
        str(uid) in data["verified"]
        or int(uid) in PRE_VERIFIED_USER_IDS
    )


def normalize_phone(p) -> str:
    translation = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789",
    )

    p = "".join(
        c for c in str(p).translate(translation)
        if c.isdigit()
    )

    if p.startswith("0098"):
        return p[2:]

    if p.startswith("0") and len(p) == 11:
        return "98" + p[1:]

    if len(p) == 10 and p.startswith("9"):
        return "98" + p

    return p


# ---------------- مدیریت مسدودیت ----------------

def banned(uid) -> bool:
    b = data["bans"].get(str(uid))

    if not b:
        return False

    try:
        until = datetime.fromisoformat(b["until"])

        if until.tzinfo is None:
            until = until.replace(tzinfo=TZ)

        if now() < until:
            return True

    except (ValueError, TypeError, KeyError):
        pass

    data["bans"].pop(str(uid), None)
    save()

    return False


# ---------------- مدیریت پیام‌ها ----------------

def track(mid):
    if mid not in data["bot_messages"]:
        data["bot_messages"].append(mid)
        save()


def untrack(mid):
    if mid in data["bot_messages"]:
        data["bot_messages"].remove(mid)
        save()


async def notify_admin(app, text):
    try:
        await app.bot.send_message(
            ADMIN_ID,
            text,
            parse_mode="HTML",
        )

    except TelegramError:
        logging.exception("خطای ارسال به مدیر")


async def safe_answer(q, text=None, show_alert=False):
    if not q:
        return

    try:
        await q.answer(
            text=text,
            show_alert=show_alert,
        )

    except BadRequest:
        pass

    except TelegramError:
        logging.exception("خطا در پاسخ به دکمه")


# ---------------- دستور شروع ----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    m = update.effective_message

    if not u or not m:
        return

    # ورود برای احراز هویت
    if context.args and context.args[0] == "verify":

        if banned(u.id):
            return await m.reply_text(
                "⛔ حساب شما مسدود است."
            )

        if is_verified(u.id):
            return await m.reply_text(
                "✅ قبلاً احراز هویت شده‌اید.",
                reply_markup=ReplyKeyboardRemove(),
            )

        kb = ReplyKeyboardMarkup(
            [
                [
                    KeyboardButton(
                        "🟢 تأیید و احراز هویت",
                        request_contact=True,
                    )
                ]
            ],
            resize_keyboard=True,
            one_time_keyboard=True,
        )

        return await m.reply_text(
            "برای احراز هویت شماره تماس خودتان را ارسال کنید.",
            reply_markup=kb,
        )

    # پنل مدیر
    if u.id == ADMIN_ID:
        return await m.reply_text(
            "سلام مدیر عزیز ❤️",
            reply_markup=ReplyKeyboardMarkup(
                [
                    ["📡 وضعیت ربات"],
                    ["🔓 رفع بن کاربر"],
                ],
                resize_keyboard=True,
            ),
        )

    if banned(u.id):
        b = datetime.fromisoformat(
            data["bans"][str(u.id)]["until"]
        )

        return await m.reply_text(
            f"⛔ حساب شما مسدود است.\n"
            f"پایان محرومیت: {b:%Y-%m-%d %H:%M}"
        )

    await m.reply_text(
        "سلام ❤️\n"
        + (
            "🟢 احراز هویت شده‌اید."
            if is_verified(u.id)
            else "ابتدا احراز هویت کنید."
        )
    )


# ---------------- پنل مدیر ----------------

async def private_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    m = update.effective_message

    if (
        not u
        or not m
        or u.id != ADMIN_ID
        or not update.effective_chat
        or update.effective_chat.type != "private"
    ):
        return

    if m.text == "📡 وضعیت ربات":

        status = {
            "وصل": "🟢 وصل است",
            "قطع": "🔴 قطع است",
        }.get(
            BOT_STATUS,
            "🟡 در حال راه‌اندازی",
        )

        return await m.reply_text(
            "وضعیت ربات: " + status
        )

    if m.text == "🔓 رفع بن کاربر":
        context.user_data["unban"] = True

        return await m.reply_text(
            "آیدی عددی کاربر را ارسال کن:"
        )

    if context.user_data.get("unban"):

        try:
            translation = str.maketrans(
                "۰۱۲۳۴۵۶۷۸۹",
                "0123456789",
            )

            uid = int(
                (m.text or "").strip().translate(translation)
            )

            if uid <= 0:
                raise ValueError

        except ValueError:
            return await m.reply_text(
                "❌ آیدی نامعتبر است."
            )

        context.user_data["unban"] = False

        if not data["bans"].pop(str(uid), None):
            return await m.reply_text(
                "ℹ️ این کاربر بن نیست."
            )

        save()

        try:
            await context.bot.send_message(
                uid,
                "🟢 محرومیت شما توسط مدیر برداشته شد.",
            )

        except TelegramError:
            pass

        await m.reply_text(
            f"✅ بن کاربر {uid} برداشته شد."
        )


# ---------------- دریافت شماره تماس ----------------

async def receive_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    m = update.effective_message

    if (
        not u
        or not m
        or not m.contact
        or not update.effective_chat
        or update.effective_chat.type != "private"
    ):
        return

    if banned(u.id):
        return await m.reply_text(
            "⛔ حساب شما مسدود است."
        )

    if m.contact.user_id != u.id:
        return await m.reply_text(
            "❌ فقط شماره خودتان پذیرفته می‌شود."
        )

    phone = normalize_phone(
        m.contact.phone_number
    )

    if not phone:
        return await m.reply_text(
            "❌ دریافت شماره ناموفق بود."
        )

    owner = data["phone_to_user"].get(phone)

    if owner and str(owner) != str(u.id):
        return await m.reply_text(
            "❌ این شماره قبلاً ثبت شده است.",
            reply_markup=ReplyKeyboardRemove(),
        )

    old = data["verified"].get(
        str(u.id),
        {},
    ).get("phone")

    if old and data["phone_to_user"].get(old) == str(u.id):
        data["phone_to_user"].pop(old, None)

    info = {
        "phone": phone,
        "verified_at": now().isoformat(),
        "name": u.full_name,
        "username": u.username or "",
    }

    data["verified"][str(u.id)] = info
    data["phone_to_user"][phone] = str(u.id)

    save()

    await db_save_verified(
        u.id,
        info,
    )

    await m.reply_text(
        "✅ احراز هویت انجام شد و به صورت دائمی ثبت گردید.",
        reply_markup=ReplyKeyboardRemove(),
    )

    await notify_admin(
        context.application,
        "🟢 کاربر جدید احراز هویت شد\n\n"
        f"نام: {escape(u.full_name)}\n"
        f"نام کاربری: @{escape(u.username or 'ندارد')}\n"
        f"آیدی تلگرام: {u.id}\n"
        f"شماره تماس: +{phone}\n"
        f"زمان: {now():%Y-%m-%d %H:%M:%S}",
    )


# ---------------- وب‌سرور سلامت ربات ----------------

class HealthHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, *args):
        pass


def web_server():
    port = int(os.getenv("PORT", "10000"))

    server = ThreadingHTTPServer(
        ("0.0.0.0", port),
        HealthHandler,
    )

    server.serve_forever()


# ---------------- حذف خودکار پیام ----------------

async def delete_later(msg, seconds=10):

    try:
        await asyncio.sleep(seconds)

        try:
            await msg.delete()

        except TelegramError:
            pass

        untrack(msg.message_id)

    except asyncio.CancelledError:
        pass


async def warning(context, text, uid, previous=None):

    kb = None

    if previous:
        kb = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "🗑 حذف درخواست قبلی",
                        callback_data=(
                            f"remove:{uid}:"
                            f"{previous['date']}:"
                            f"{previous['message_id']}"
                        ),
                    )
                ]
            ]
        )

    msg = await context.bot.send_message(
        GROUP_ID,
        text,
        reply_markup=kb,
    )

    track(msg.message_id)

    context.application.create_task(
        delete_later(msg)
    )


# ---------------- هشدار احراز هویت ----------------

async def verify_warning(context, u):

    me = await context.bot.get_me()

    kb = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🔐 ورود به ربات و احراز هویت",
                    url=f"https://t.me/{me.username}?start=verify",
                )
            ]
        ]
    )

    msg = await context.bot.send_message(
        GROUP_ID,
        f"🔒 {escape(u.full_name)} عزیز، "
        "برای ثبت درخواست ابتدا احراز هویت کنید.",
        parse_mode="HTML",
        reply_markup=kb,
    )

    track(msg.message_id)

    context.application.create_task(
        delete_later(msg, 5)
    )


# ---------------- ثبت گزارش ----------------

async def handle_report(q, context):

    try:
        _, uid_str, date = q.data.split(":", 2)
        uid = int(uid_str)

    except (ValueError, IndexError):
        return await safe_answer(
            q,
            "درخواست نامعتبر است.",
            show_alert=True,
        )

    a = data["active"].get(
        key(uid, date)
    )

    if (
        not q.message
        or not a
        or a.get("message_id") != q.message.message_id
    ):
        return await safe_answer(
            q,
            "❌ این درخواست دیگر فعال نیست.",
            show_alert=True,
        )

    if banned(q.from_user.id):
        return await safe_answer(
            q,
            "⛔ حساب شما مسدود است.",
            show_alert=True,
        )

    rk = f"{q.message.message_id}:{q.from_user.id}"

    if (
        rk in data["reported"]
        or any(
            x.get("report_key") == rk
            for x in data["report_drafts"].values()
        )
    ):
        return await safe_answer(
            q,
            "قبلاً گزارش داده‌اید.",
            show_alert=True,
        )

    rid = f"{q.message.message_id}_{q.from_user.id}"

    reporter = data["verified"].get(
        str(q.from_user.id),
        {},
    )

    owner = data["verified"].get(
        str(uid),
        {},
    )

    data["report_drafts"][rid] = {
        "report_key": rk,
        "reporter_id": q.from_user.id,
        "reporter_name": q.from_user.full_name,
        "reporter_username": q.from_user.username or "",
        "reporter_phone": reporter.get("phone", ""),
        "owner_id": uid,
        "owner_name": owner.get("name", ""),
        "owner_username": owner.get("username", ""),
        "owner_phone": owner.get("phone", ""),
        "date": date,
        "message_id": q.message.message_id,
        "original_text": q.message.text or "",
        "created_at": now().isoformat(),
    }

    save()

    kb = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "✅ تأیید گزارش",
                    callback_data=f"rconfirm:{rid}",
                )
            ],
            [
                InlineKeyboardButton(
                    "❌ لغو گزارش",
                    callback_data=f"rcancel:{rid}",
                )
            ],
        ]
    )

    try:
        await context.bot.send_message(
            q.from_user.id,
            "⚠️ آیا از ثبت گزارش اطمینان دارید؟\n\n"
            "در صورت رد گزارش توسط مدیر، حساب شما ۲ روز مسدود می‌شود.\n"
            "مدارک را حداکثر تا نیم ساعت برای مدیر ارسال کنید: @mk0sk",
            reply_markup=kb,
        )

        await safe_answer(
            q,
            "پیام تأیید به پیوی شما ارسال شد.",
            show_alert=True,
        )

    except TelegramError:
        data["report_drafts"].pop(rid, None)
        save()

        await safe_answer(
            q,
            "ابتدا در پیوی ربات /start را بزنید.",
            show_alert=True,
        )


# ---------------- تأیید یا لغو گزارش ----------------

async def report_confirmation(q, context):

    action, rid = q.data.split(":", 1)

    d = data["report_drafts"].get(rid)

    if not d:
        return await safe_answer(
            q,
            "گزارش موجود نیست.",
            show_alert=True,
        )

    if q.from_user.id != d["reporter_id"]:
        return await safe_answer(
            q,
            "این گزارش متعلق به شما نیست.",
            show_alert=True,
        )

    if action == "rcancel":

        data["report_drafts"].pop(rid, None)
        save()

        await safe_answer(q)

        return await q.edit_message_text(
            "❌ گزارش لغو شد."
        )

    if d["report_key"] in data["reported"]:
        return await safe_answer(
            q,
            "گزارش قبلاً ثبت شده است.",
            show_alert=True,
        )

    data["reported"].append(
        d["report_key"]
    )

    data["reports"][rid] = d
    data["report_drafts"].pop(rid, None)

    save()

    ph = lambda p: escape(
        "+" + p if p else "ثبت نشده"
    )

    text = (
        "🚨 <b>گزارش جدید کد غذا</b>\n\n"
        f"📌 درخواست:\n{escape(d['original_text'])}\n\n"
        f"👤 صاحب درخواست: {escape(d['owner_name'] or 'نامشخص')}\n"
        f"نام کاربری: @{escape(d['owner_username'] or 'ندارد')}\n"
        f"آیدی: <code>{d['owner_id']}</code>\n"
        f"شماره: {ph(d['owner_phone'])}\n\n"
        f"📝 گزارش‌دهنده: {escape(d['reporter_name'])}\n"
        f"نام کاربری: @{escape(d['reporter_username'] or 'ندارد')}\n"
        f"آیدی: <code>{d['reporter_id']}</code>\n"
        f"شماره: {ph(d['reporter_phone'])}\n\n"
        f"📅 {now():%Y-%m-%d} "
        f"⏰ {now():%H:%M:%S}\n"
        "📸 مدارک: @mk0sk"
    )

    kb = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "✅ تأیید گزارش",
                    callback_data=f"adminapprove:{rid}",
                ),
                InlineKeyboardButton(
                    "❌ رد گزارش",
                    callback_data=f"adminreject:{rid}",
                ),
            ]
        ]
    )

    try:
        await context.bot.send_message(
            ADMIN_ID,
            text,
            parse_mode="HTML",
            reply_markup=kb,
        )

        await safe_answer(q)

        await q.edit_message_text(
            "✅ گزارش ثبت شد. مدارک را برای مدیر ارسال کنید: @mk0sk"
        )

    except TelegramError:
        await safe_answer(
            q,
            "❌ ارسال گزارش ناموفق بود.",
            show_alert=True,
        )


# ---------------- تصمیم مدیر درباره گزارش ----------------

async def admin_decision(q, context):

    if q.from_user.id != ADMIN_ID:
        return await safe_answer(
            q,
            "فقط مدیر مجاز است.",
            show_alert=True,
        )

    action, rid = q.data.split(":", 1)

    d = data["reports"].pop(rid, None)

    if not d:
        return await safe_answer(
            q,
            "گزارش قبلاً بررسی شده است.",
            show_alert=True,
        )

    uid = int(d["reporter_id"])

    if action == "adminreject":

        until = now() + timedelta(hours=48)

        data["bans"][str(uid)] = {
            "until": until.isoformat(),
            "reason": "رد گزارش تخلف",
            "created_at": now().isoformat(),
        }

        msg = (
            f"❌ گزارش رد شد و حساب شما تا "
            f"{until:%Y-%m-%d %H:%M} مسدود شد."
        )

        kb = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "🔓 رفع بن کاربر",
                        callback_data=f"unban:{uid}",
                    )
                ]
            ]
        )

    else:

        msg = "✅ گزارش شما توسط مدیر تأیید شد."
        kb = None

    save()

    try:
        await context.bot.send_message(
            uid,
            msg,
        )

    except TelegramError:
        pass

    try:
        await q.edit_message_reply_markup(
            reply_markup=kb
        )

    except TelegramError:
        pass

    await safe_answer(
        q,
        "عملیات انجام شد.",
    )


# ---------------- رفع مسدودیت با دکمه ----------------

async def unban_button(q, context):

    if q.from_user.id != ADMIN_ID:
        return await safe_answer(
            q,
            "فقط مدیر مجاز است.",
            show_alert=True,
        )

    try:
        uid = int(
            q.data.split(":")[1]
        )

    except (ValueError, IndexError):
        return await safe_answer(
            q,
            "آیدی نامعتبر است.",
            show_alert=True,
        )

    if not data["bans"].pop(str(uid), None):
        return await safe_answer(
            q,
            "کاربر بن نیست.",
            show_alert=True,
        )

    save()

    try:
        await context.bot.send_message(
            uid,
            "🟢 محرومیت شما توسط مدیر برداشته شد.",
        )

    except TelegramError:
        pass

    try:
        await q.edit_message_reply_markup(
            reply_markup=None
        )

    except TelegramError:
        pass

    await safe_answer(
        q,
        "بن برداشته شد.",
    )

    await notify_admin(
        context.application,
        f"🔓 بن کاربر {uid} برداشته شد.",
    )


# ---------------- حذف درخواست ----------------

async def delete_request(q, context):

    try:
        uid = int(
            q.data.split(":")[1]
        )

    except (ValueError, IndexError):
        return await safe_answer(q)

    if q.from_user.id not in (uid, ADMIN_ID):
        return await safe_answer(
            q,
            "اجازه حذف ندارید.",
            show_alert=True,
        )

    mid = (
        q.message.message_id
        if q.message
        else None
    )

    found = next(
        (
            k
            for k, v in data["active"].items()
            if k.startswith(f"{uid}:")
            and v.get("message_id") == mid
        ),
        None,
    )

    if not found:
        return await safe_answer(
            q,
            "درخواست فعال نیست.",
            show_alert=True,
        )

    try:
        await q.message.delete()

    except TelegramError:
        return await safe_answer(
            q,
            "حذف پیام ناموفق بود.",
            show_alert=True,
        )

    data["active"].pop(found, None)

    untrack(mid)
    save()

    await safe_answer(
        q,
        "✅ درخواست حذف شد.",
    )


# ---------------- حذف درخواست قبلی ----------------

async def remove_previous(q, context):

    try:
        _, uid_str, date, mid_str = q.data.split(":")

        uid = int(uid_str)
        mid = int(mid_str)

    except (ValueError, IndexError):
        return await safe_answer(q)

    if q.from_user.id != uid:
        return await safe_answer(
            q,
            "فقط صاحب درخواست می‌تواند حذف کند.",
            show_alert=True,
        )

    k = key(uid, date)

    a = data["active"].get(k)

    if not a or a.get("message_id") != mid:
        return await safe_answer(
            q,
            "درخواست قبلی پیدا نشد.",
            show_alert=True,
        )

    try:
        await context.bot.delete_message(
            GROUP_ID,
            mid,
        )

    except TelegramError:
        pass

    data["active"].pop(k, None)

    untrack(mid)
    save()

    try:
        await q.message.delete()

    except TelegramError:
        pass

    await safe_answer(q)


# ---------------- مدیریت تمام دکمه‌ها ----------------

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):

    q = update.callback_query

    if not q:
        return

    c = q.data or ""

    routes = {
        "report:": handle_report,
        "rconfirm:": report_confirmation,
        "rcancel:": report_confirmation,
        "adminapprove:": admin_decision,
        "adminreject:": admin_decision,
        "unban:": unban_button,
        "delete:": delete_request,
        "remove:": remove_previous,
    }

    for prefix, fn in routes.items():

        if c.startswith(prefix):
            return await fn(q, context)

    if c.startswith("opt:"):

        try:
            _, option, target = c.split(":", 2)

        except ValueError:
            return await safe_answer(q)

        if target != "today":
            return await safe_answer(q)

    else:
        option = c

    if option not in OPTIONS:
        return await safe_answer(q)

    u = q.from_user

    if banned(u.id):

        b = datetime.fromisoformat(
            data["bans"][str(u.id)]["until"]
        )

        return await safe_answer(
            q,
            f"⛔ بن هستید تا {b:%Y-%m-%d %H:%M}",
            show_alert=True,
        )

    await safe_answer(q)

    # بررسی احراز هویت
    if not is_verified(u.id):

        try:
            await verify_warning(
                context,
                u,
            )

        except TelegramError:
            logging.exception("خطای احراز هویت")

        return

    t = now()

    date = t.date().isoformat()

    k = key(
        u.id,
        date,
    )

    # بررسی محدودیت زمانی
    cd = data["cooldowns"].get(k)

    if cd:

        try:
            until = datetime.fromisoformat(cd)

            if t < until:

                mins = max(
                    1,
                    int(
                        (until - t).total_seconds() + 59
                    ) // 60,
                )

                return await warning(
                    context,
                    f"⏳ لطفاً {mins} دقیقه دیگر صبر کنید.",
                    u.id,
                )

        except (ValueError, TypeError):
            data["cooldowns"].pop(k, None)

    # بررسی درخواست قبلی
    old = data["active"].get(k)

    if old:

        return await warning(
            context,
            "⚠️ قبلاً درخواست ثبت کرده‌اید. "
            "ابتدا درخواست قبلی را حذف کنید.",
            u.id,
            old,
        )

    # تاریخ شمسی
    j = jdatetime.date.fromgregorian(
        date=t.date()
    )

    date_text = (
        f"{WEEKDAYS[t.weekday()]}، "
        f"{j.day} {MONTHS[j.month - 1]} {j.year}"
    )

    # متن درخواست
    text = (
        f'<a href="tg://user?id={u.id}">'
        f'{escape(u.full_name)}</a>\n'
        f"{OPTIONS[option]}\n"
        "🟢 احراز هویت شده\n\n"
        f"📅 {date_text}\n"
        f"⏰ ساعت ثبت: {t:%H:%M:%S}"
    )

    kb = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🗑 حذف پیام",
                    callback_data=f"delete:{u.id}:{date}",
                ),
                InlineKeyboardButton(
                    "🟠 گزارش",
                    callback_data=f"report:{u.id}:{date}",
                ),
            ]
        ]
    )

    sent = await context.bot.send_message(
        GROUP_ID,
        text,
        parse_mode="HTML",
        reply_markup=kb,
    )

    data["active"][k] = {
        "message_id": sent.message_id,
        "date": date,
        "user_id": u.id,
    }

    data["cooldowns"][k] = (
        t + timedelta(minutes=COOLDOWN)
    ).isoformat()

    track(sent.message_id)

    save()


# ---------------- پاک‌سازی پیام‌های قدیمی ----------------

async def cleanup(app):

    today = now().date().isoformat()

    active = {
        k: v
        for k, v in data["active"].items()
        if (
            isinstance(v, dict)
            and v.get("date", "") >= today
        )
    }

    keep = {
        v["message_id"]
        for v in active.values()
        if v.get("message_id")
    }

    panel = data.get("panel_message_id")

    for mid in list(data["bot_messages"]):

        if mid not in keep and mid != panel:

            try:
                await app.bot.delete_message(
                    GROUP_ID,
                    mid,
                )

            except TelegramError:
                pass

    data["active"] = active

    data["cooldowns"] = {
        k: v
        for k, v in data["cooldowns"].items()
        if k.rsplit(":", 1)[-1] >= today
    }

    data["bot_messages"] = list(
        keep | ({panel} if panel else set())
    )

    data["reminder_message_id"] = None

    save()


# ---------------- اجرای زمان‌بندی‌ها ----------------

async def _loop_task(coro_factory):

    try:

        while True:
            await coro_factory()

    except asyncio.CancelledError:
        pass


# ---------------- زمان‌بندی پاک‌سازی ----------------

async def cleanup_scheduler(app):

    async def step():

        t = now().replace(
            hour=14,
            minute=0,
            second=0,
            microsecond=0,
        )

        if t <= now():
            t += timedelta(days=1)

        await asyncio.sleep(
            max(
                1.0,
                (t - now()).total_seconds(),
            )
        )

        try:
            await cleanup(app)

        except Exception:
            logging.exception("خطای پاک‌سازی")

    await _loop_task(step)


# ---------------- زمان‌بندی یادآوری غذا ----------------

async def reminder_scheduler(app):

    async def step():

        t = now()

        target = (
            t + timedelta(
                days=(2 - t.weekday()) % 7
            )
        ).replace(
            hour=0,
            minute=1,
            second=0,
            microsecond=0,
        )

        if target <= t:
            target += timedelta(days=7)

        await asyncio.sleep(
            max(
                1.0,
                (target - t).total_seconds(),
            )
        )

        try:

            msg = await app.bot.send_message(
                GROUP_ID,
                "🍽 کد غذا رزرو کنید یادتون نره 😉",
            )

            data["reminder_message_id"] = msg.message_id

            track(msg.message_id)

            save()

        except Exception:
            logging.exception("خطای یادآوری")

    await _loop_task(step)


# ---------------- بررسی اتصال ربات ----------------

async def connection_monitor(app):

    global BOT_STATUS

    async def step():

        global BOT_STATUS

        await asyncio.sleep(30)

        try:

            await app.bot.get_me()

            if BOT_STATUS != "وصل":

                BOT_STATUS = "وصل"

                await notify_admin(
                    app,
                    "🟢 ربات وصل شد.",
                )

        except Exception:

            logging.exception("خطای اتصال")

            if BOT_STATUS != "قطع":

                BOT_STATUS = "قطع"

                await notify_admin(
                    app,
                    "🔴 ارتباط ربات با تلگرام قطع شد.",
                )

    await _loop_task(step)


# ---------------- راه‌اندازی اولیه ----------------

async def post_init(app: Application):

    global BOT_STATUS

    await db_load_verified()

    await notify_admin(
        app,
        "🟡 ربات در حال راه‌اندازی است.",
    )

    try:

        await app.bot.get_me()

        BOT_STATUS = "وصل"

        await notify_admin(
            app,
            "🟢 ربات وصل شد.",
        )

    except Exception:

        BOT_STATUS = "قطع"

        logging.exception(
            "اتصال اولیه ناموفق بود."
        )

    TASKS.clear()

    TASKS.extend(
        [
            app.create_task(
                cleanup_scheduler(app)
            ),
            app.create_task(
                reminder_scheduler(app)
            ),
            app.create_task(
                connection_monitor(app)
            ),
        ]
    )


# ---------------- خاموش شدن ربات ----------------

async def post_shutdown(app: Application):

    for task in TASKS:

        if not task.done():
            task.cancel()

    if TASKS:

        await asyncio.gather(
            *TASKS,
            return_exceptions=True,
        )

    TASKS.clear()


# ---------------- اجرای اصلی ----------------

def main():

    # اجرای وب‌سرور
    threading.Thread(
        target=web_server,
        daemon=True,
    ).start()

    # ساخت ربات
    app = (
        Application.builder()
        .token(TOKEN)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    # دستورات
    app.add_handler(
        CommandHandler(
            "start",
            start,
        )
    )

    # دریافت شماره تماس
    app.add_handler(
        MessageHandler(
            filters.CONTACT,
            receive_contact,
        )
    )

    # پیام‌های خصوصی مدیر
    app.add_handler(
        MessageHandler(
            filters.ChatType.PRIVATE
            & filters.TEXT
            & ~filters.COMMAND,
            private_status,
        )
    )

    # دکمه‌های ربات
    app.add_handler(
        CallbackQueryHandler(button)
    )

    # اجرای ربات
    app.run_polling(
        drop_pending_updates=True
    )


if __name__ == "__main__":
    main()

"""
Telegram Ko'p Fanli Test Boti
Turli fanlardan 10 ta savol bilan test o'tkazuvchi bot

aiogram 3.24 yordamida Telegram Bot API bilan ishlaydi
"""

import asyncio
import logging
import random
from typing import Dict, List, Tuple
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.filters.callback_data import CallbackData
from enum import Enum

# Muhit o'zgaruvchilarini yuklash
load_dotenv()

# Konfiguratsiyani import qilish
import config
from ai_generator import generate_ai_questions

# Loglarni sozlash
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot va dispetcherni ishga tushirish
BOT_TOKEN = config.TOKEN
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN muhit o'zgaruvchilarida topilmadi!")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ============================================================================
# CALLBACK UCHUN MA'LUMOTLAR STRUKTURASI
# ============================================================================

class SubjectEnum(str, Enum):
    """Fanlar ro'yxati"""
    MATH = "matematika"
    ENGLISH = "ingliz_tili"
    UZBEK = "ona_tili"
    LITERATURE = "adabiyot"
    BIOLOGY = "biologiya"
    CHEMISTRY = "kimyo"
    HISTORY = "tarix"
    WORLD_HISTORY = "jahon_tarix"


class DifficultyEnum(str, Enum):
    """Qiyinlik darajalari"""
    EASY = "oson"
    MEDIUM = "ortacha"
    HARD = "qiyin"


class SubjectCallback(CallbackData, prefix="subject"):
    """Fan tanlash uchun callback ma'lumotlari"""
    subject: SubjectEnum


class DifficultyCallback(CallbackData, prefix="difficulty"):
    """Qiyinlik darajasini tanlash uchun callback"""
    subject: SubjectEnum
    difficulty: DifficultyEnum


class QuestionCallback(CallbackData, prefix="quiz"):
    """Savollarga javoblar uchun callback ma'lumotlari"""
    question_id: int
    answer_id: int
    is_correct: bool


# Fan ma'lumotlarining lug'ati
SUBJECTS = {
    SubjectEnum.MATH: {
        "name": "📐 Matematika",
        "emoji": "🔢",
        "description": "Matematik savollar"
    },
    SubjectEnum.ENGLISH: {
        "name": "🇬🇧 Ingliz Tili",
        "emoji": "🔤",
        "description": "Ingliz tiliga oid savollar"
    },
    SubjectEnum.UZBEK: {
        "name": "🇺🇿 Ona Tili",
        "emoji": "📝",
        "description": "Uzbek tiliga oid savollar"
    },
    SubjectEnum.LITERATURE: {
        "name": "📚 Adabiyot",
        "emoji": "📖",
        "description": "Adabiyotga oid savollar"
    },
    SubjectEnum.BIOLOGY: {
        "name": "🧬 Biologiya",
        "emoji": "🦠",
        "description": "Biologiyaga oid savollar"
    },
    SubjectEnum.CHEMISTRY: {
        "name": "⚗️ Kimyo",
        "emoji": "🧪",
        "description": "Kimyoga oid savollar"
    },
    SubjectEnum.HISTORY: {
        "name": "📜 O'zbek Tarixi",
        "emoji": "🏛️",
        "description": "O'zbek tarihiga oid savollar"
    },
    SubjectEnum.WORLD_HISTORY: {
        "name": "🌍 Jahon Tarixi",
        "emoji": "🗺️",
        "description": "Jahon tarihiga oid savollar"
    }
}

# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - MATEMATIKA
# ============================================================================

def generate_math_easy(question_num: int) -> dict:
    """Oson matematika savoli (qo'shish, ayirish)"""
    operation = random.choice(['+', '-'])
    
    if operation == '+':
        a = random.randint(1, 50)
        b = random.randint(1, 50)
        correct_answer = a + b
        question_text = f"{a} + {b}"
    else:
        a = random.randint(10, 100)
        b = random.randint(1, a - 1)
        correct_answer = a - b
        question_text = f"{a} - {b}"
    
    wrong_answers = []
    while len(wrong_answers) < 3:
        offset = random.randint(-10, 10)
        if offset == 0:
            continue
        wrong = correct_answer + offset
        if wrong > 0 and wrong not in wrong_answers and wrong != correct_answer:
            wrong_answers.append(wrong)
    
    answers = [correct_answer] + wrong_answers
    random.shuffle(answers)
    correct_index = answers.index(correct_answer)
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10 (Oson)\n\n{question_text} = ?",
        "answers": [str(ans) for ans in answers],
        "correct": correct_index
    }


def generate_math_medium(question_num: int) -> dict:
    """O'rta qiyinlikdagi matematika savoli (ko'paytirish, bo'lish)"""
    operation = random.choice(['*', '/'])
    
    if operation == '*':
        a = random.randint(2, 15)
        b = random.randint(2, 15)
        correct_answer = a * b
        question_text = f"{a} × {b}"
    else:
        b = random.randint(2, 12)
        quotient = random.randint(2, 20)
        a = b * quotient
        correct_answer = quotient
        question_text = f"{a} ÷ {b}"
    
    wrong_answers = []
    while len(wrong_answers) < 3:
        offset = random.randint(-5, 5)
        if offset == 0:
            continue
        wrong = correct_answer + offset
        if wrong > 0 and wrong not in wrong_answers and wrong != correct_answer:
            wrong_answers.append(wrong)
    
    answers = [correct_answer] + wrong_answers
    random.shuffle(answers)
    correct_index = answers.index(correct_answer)
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10 (O'rta)\n\n{question_text} = ?",
        "answers": [str(ans) for ans in answers],
        "correct": correct_index
    }


def generate_math_hard(question_num: int) -> dict:
    """Qiyin matematika savoli"""
    question_type = random.choice(['power', 'equation', 'complex'])
    
    if question_type == 'power':
        base1 = random.randint(2, 5)
        exp1 = random.randint(2, 3)
        base2 = random.randint(2, 5)
        exp2 = random.randint(2, 3)
        correct_answer = (base1 ** exp1) + (base2 ** exp2)
        question_text = f"{base1}^{exp1} + {base2}^{exp2}"
        
    elif question_type == 'equation':
        a = random.randint(10, 30)
        b = random.randint(40, 80)
        correct_answer = b - a
        question_text = f"Agar x + {a} = {b} bo'lsa, x = ?"
        
    else:
        a = random.randint(5, 20)
        b = random.randint(5, 20)
        c = random.randint(2, 5)
        d = random.randint(5, 15)
        correct_answer = (a + b) * c - d
        question_text = f"({a} + {b}) × {c} - {d}"
    
    wrong_answers = []
    while len(wrong_answers) < 3:
        offset = random.randint(-10, 10)
        if offset == 0:
            continue
        wrong = correct_answer + offset
        if wrong > 0 and wrong not in wrong_answers and wrong != correct_answer:
            wrong_answers.append(wrong)
    
    answers = [correct_answer] + wrong_answers
    random.shuffle(answers)
    correct_index = answers.index(correct_answer)
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10 (Qiyin)\n\n{question_text} = ?",
        "answers": [str(ans) for ans in answers],
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - INGLIZ TILI
# ============================================================================

ENGLISH_QUESTIONS_DATA = [
    ("What is the past tense of 'go'?", ["went", "goes", "gone", "going"], 0),
    ("Which word means 'very happy'?", ["sad", "joyful", "angry", "tired"], 1),
    ("Complete: 'She ___ in London.'", ["live", "lives", "lived", "living"], 1),
    ("What is the opposite of 'hot'?", ["warm", "cold", "cool", "freeze"], 1),
    ("Choose the correct spelling:", ["beautiful", "beautifull", "bueatiful", "beatiful"], 0),
    ("'To sleep' in past tense:", ["sleeped", "sleeps", "slept", "sleeping"], 2),
    ("What does 'happy' mean?", ["sad", "joyful", "tired", "angry"], 1),
    ("Fill in: 'I ___ English every day.'", ["study", "studies", "studied", "studying"], 0),
    ("Opposite of 'big' is:", ["small", "large", "tiny", "huge"], 0),
    ("'Run' in past tense:", ["runned", "ran", "running", "runs"], 1),
    ("What is the plural of 'child'?", ["childs", "children", "childes", "childrens"], 1),
    ("Choose correct: 'He ___ to school yesterday.'", ["go", "goes", "went", "going"], 2),
    ("What does 'beautiful' mean?", ["ugly", "pretty", "sad", "angry"], 1),
    ("'Eat' in past tense:", ["eated", "ate", "eating", "eats"], 1),
    ("Opposite of 'fast' is:", ["quick", "slow", "rapid", "speedy"], 1),
    ("Fill in: 'They ___ playing football.'", ["is", "am", "are", "was"], 2),
    ("What is the past tense of 'write'?", ["writed", "wrote", "writing", "writes"], 1),
    ("Choose the correct sentence:", ["He don't like it", "He doesn't like it", "He not like it", "He no like it"], 1),
    ("'Buy' in past tense:", ["buyed", "bought", "buying", "buys"], 1),
    ("What does 'angry' mean?", ["happy", "sad", "mad", "tired"], 2),
    ("Fill in: 'She ___ a doctor.'", ["am", "is", "are", "be"], 1),
    ("Opposite of 'old' is:", ["ancient", "young", "aged", "elderly"], 1),
    ("'Think' in past tense:", ["thinked", "thought", "thinking", "thinks"], 1),
    ("What is the plural of 'mouse'?", ["mouses", "mice", "mousies", "mouse"], 1),
    ("Choose correct: '___ you like tea?'", ["Does", "Do", "Is", "Are"], 1),
    ("'Swim' in past tense:", ["swimmed", "swam", "swimming", "swims"], 1),
    ("What does 'difficult' mean?", ["easy", "simple", "hard", "soft"], 2),
    ("Fill in: 'We ___ friends.'", ["is", "am", "are", "be"], 2),
    ("Opposite of 'dark' is:", ["black", "light", "dim", "shadow"], 1),
    ("'See' in past tense:", ["seed", "saw", "seeing", "sees"], 1),
]

def generate_english_question(question_num: int) -> dict:
    """Ingliz tilidan savol yaratish"""
    question_text, answers, correct_index = ENGLISH_QUESTIONS_DATA[question_num % len(ENGLISH_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - ONA TILI (UZBEK)
# ============================================================================

UZBEK_QUESTIONS_DATA = [
    ("'Kitob' so'zining ko'plik shakli:", ["kitoblar", "kitobni", "kitobda", "kitobka"], 0),
    ("Qaysi so'z o'timsizdir?", ["o'qi", "chiz", "yuramoq", "yur"], 3),
    ("'Odam' so'zining hemaya shakli:", ["odam izofati", "odam bilan", "odam vositasi", "odam devoni"], 1),
    ("Qaysi son?", ["qizil", "sakkiz", "katta", "yaxshi"], 1),
    ("'Yozish' feeli qaysi zamonida: 'Men yozdim'?", ["hozirgi", "o'tgan o'tgan", "o'tgan", "kelasi"], 2),
    ("'Bola' so'zining ismlarini qo'l tuting:", ["bolalarni", "bolalar", "bolalarning", "bolalarida"], 1),
    ("Qaysi so'z ot?", ["yaxshi", "askar", "yuri", "sho'nadi"], 1),
    ("'Shirin' so'zi:", ["ot", "sifat", "fel", "ravish"], 1),
    ("Qaysi so'z fe'l?", ["red", "ravshan", "maslah", "o'q"], 3),
    ("'Mektab' so'zining izofa shakli:", ["mektabning", "mektalari", "mektabda", "mektabka"], 0),
    ("'Yurish' fe'lining hozirgi zamoni:", ["yurdim", "yuraman", "yurgan", "yuradi"], 1),
    ("Qaysi so'z sifat?", ["tog'", "chiroyli", "yugur", "mashina"], 1),
    ("'Daryo' so'zining ko'plik shakli:", ["daryolar", "daryoni", "daryoda", "daryoga"], 0),
    ("Qaysi gap to'g'ri?", ["Men kitob o'qi", "Men kitob o'qidim", "Men kitob o'qimoq", "Men kitob o'qish"], 1),
    ("'Tez' so'zi qaysi so'z turkumi?", ["ot", "sifat", "fe'l", "ravish"], 3),
    ("Qaysi so'z ravish?", ["yaxshi", "sekin", "katta", "chiroyli"], 1),
    ("'Gul' so'zining ko'plik shakli:", ["gullar", "gulni", "gulda", "gulga"], 0),
    ("'O'quvchi' so'zi qaysi turkum?", ["fe'l", "ot", "sifat", "ravish"], 1),
    ("Qaysi gap so'roq gap?", ["Men bordim.", "Sen borasan.", "Kim keldi?", "Ular ketdi."], 2),
    ("'Katta' so'zining antonimi:", ["kichik", "baland", "uzun", "keng"], 0),
    ("'Men boraman' gapida nechta so'z bor?", ["1", "2", "3", "4"], 1),
    ("Qaysi so'z ko'makchi?", ["bilan", "katta", "yaxshi", "gul"], 0),
    ("'Daftar' so'zining tushum kelishigi:", ["daftarlar", "daftarni", "daftarda", "daftarga"], 1),
    ("Fe'lning kelasi zamoni:", ["bordim", "boraman", "borgan", "boradi"], 1),
    ("Qaysi so'z bog'lovchi?", ["va", "katta", "yaxshi", "maktab"], 0),
    ("'Uy' so'zining jo'nalish kelishigi:", ["uyda", "uyni", "uyga", "uydan"], 2),
    ("Undov so'ziga misol:", ["voh", "va", "lekin", "ammo"], 0),
    ("'Do'stim keldi' gapida ega:", ["keldi", "do'stim", "gapida", "ega"], 1),
    ("Qaysi gap buyruq gap?", ["Men bordim.", "Kitob o'qi!", "U keldi.", "Ular ketdi."], 1),
    ("'Suv' so'zining chiqish kelishigi:", ["suvda", "suvni", "suvga", "suvdan"], 3),
]

def generate_uzbek_question(question_num: int) -> dict:
    """Uzbek tilidan savol yaratish"""
    question_text, answers, correct_index = UZBEK_QUESTIONS_DATA[question_num % len(UZBEK_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - ADABIYOT
# ============================================================================

LITERATURE_QUESTIONS_DATA = [
    ("'Alisher Navoi'ning mashhur asari:", ["Khonum", "Hamsa", "Devan", "Shoh va faqir"], 1),
    ("'Buyuk Ipak Yo'li' kim tomonidan yozilgan?", ["Qodiriy", "Fitrat", "Navoi", "Qadir Amal"], 0),
    ("'Mualliqa' ta'rifi:", ["she'r jangari", "qasida", "rubai", "musammah"], 2),
    ("Mirtemir'ning eng mashhur asari:", ["Anvar-i Suhayli", "Khamsa", "Divan", "Gulistan"], 0),
    ("Firdavosi'ning asarini ko'rsating:", ["Shahnoma", "Rubaiyat", "Divan", "Gulistan"], 0),
    ("Abdulla Qodiriy asariga misol:", ["O'tkan kunlar", "Navobiy", "Khonum", "Hamsa"], 0),
    ("Bahauddin Naqshbandi qaysi adib?", ["she'r", "falsafa", "hikoya", "drama"], 1),
    ("'Fitrat' ni o'zi faoliyati:", ["nasir", "she'ir", "tafsirchi", "hammasini"], 0),
    ("Jadid adabiyotining yo'g'otilavchisi:", ["Qodiriy", "Fitrat", "Navoi", "Avloniy"], 1),
    ("Nomli asarni ko'rsating: 'Onam':", ["she'r", "hikoya", "roman", "drama"], 2),
    ("Bobur qaysi asarni yozgan?", ["Boburnoma", "Shahnoma", "Hamsa", "Divan"], 0),
    ("'Mehrobdan chayon' asarining muallifi:", ["Qodiriy", "Hamza", "Fitrat", "Cho'lpon"], 1),
    ("Cho'lpon qaysi janrda yozgan?", ["she'r", "roman", "drama", "barchasi"], 3),
    ("'Kecha va kunduz' romanining muallifi:", ["Cho'lpon", "Qodiriy", "Oybek", "Hamza"], 0),
    ("Oybek'ning mashhur romani:", ["Navoi", "Kutlug' qon", "Ikki eshik", "Mehrobdan chayon"], 0),
    ("Hamza Hakimzoda qaysi asar yozgan?", ["Zaharli hayot", "Boburnoma", "Hamsa", "Guliston"], 0),
    ("Navoiy 'Hamsa'da nechta doston bor?", ["3", "4", "5", "6"], 2),
    ("'Lison ut-tayr' muallifi:", ["Navoiy", "Jomiy", "Lutfiy", "Sakkokiy"], 0),
    ("G'afur G'ulom qaysi janrda mashhur?", ["she'r", "roman", "drama", "hikoya"], 0),
    ("'Shum bola' asarining muallifi:", ["G'afur G'ulom", "Cho'lpon", "Oybek", "Hamza"], 0),
    ("Alisher Navoiy qaysi asrda yashagan?", ["13-asr", "14-asr", "15-asr", "16-asr"], 2),
    ("O'zbek adabiyotining otasi kim?", ["Navoiy", "Bobur", "Qodiriy", "Fitrat"], 0),
    ("'Farhod va Shirin' qaysi turkumga kiradi?", ["Hamsa", "Divan", "Maqolalar", "Hikoyalar"], 0),
    ("Abdulla Oripov qaysi janrda mashhur?", ["she'r", "roman", "drama", "hikoya"], 0),
    ("'Hayrat ul-abror' muallifi:", ["Navoiy", "Jomiy", "Bobur", "Lutfiy"], 0),
    ("Erkin Vohidov qaysi janrda yozgan?", ["she'r", "roman", "drama", "hikoya"], 0),
    ("'Saddi Iskandariy' qaysi asarga kiradi?", ["Hamsa", "Divan", "Boburnoma", "Guliston"], 0),
    ("Muqimiy qaysi janrda mashhur?", ["hajviy she'r", "roman", "drama", "doston"], 0),
    ("Furqat qaysi asrda yashagan?", ["17-asr", "18-asr", "19-asr", "20-asr"], 2),
    ("'Layli va Majnun' muallifi:", ["Navoiy", "Nizomiy", "Jomiy", "Bobur"], 0),
]

def generate_literature_question(question_num: int) -> dict:
    """Adabiyotdan savol yaratish"""
    question_text, answers, correct_index = LITERATURE_QUESTIONS_DATA[question_num % len(LITERATURE_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - BIOLOGIYA
# ============================================================================

BIOLOGY_QUESTIONS_DATA = [
    ("Qaysi taomil hujayra asosidan tayyorqaadi?", ["O'simlik", "Hayvon", "Odam", "Protoplazma"], 3),
    ("Quvvat olinadi:", ["O'simlik", "Qushi", "Hayvon", "Mitoxondriya"], 3),
    ("Quyon qanday hayvon:", ["Cho'pchilashtiruvchi", "Go'shtboqar", "Omnivorous", "Cho'pot"], 0),
    ("O'simlikda fotosentez sodir bo'ladi:", ["Hujayrada", "Mitoxondriyada", "Xloroplaatda", "Yadroda"], 2),
    ("Odamda nechta asosiy suyak:", ["206", "186", "220", "150"], 0),
    ("Qon tarkibidagi qizil sellari:", ["Leykositlar", "Eritrositlar", "Tromositlar", "Immunoglobulin"], 1),
    ("Og'iz toshida yotadi:", ["Tez o'sangan", "Belgilar", "Amallar", "Salivar"], 0),
    ("Xromosoma soni turida:", ["46", "44", "48", "52"], 0),
    ("Bemorlikka sabab:", ["Genetika", "Infeksiya", "Muhit", "Hammasini"], 3),
    ("Ferment bu:", ["Protein", "Yog'", "Karbohidrat", "Nukleotid"], 0),
    ("DNK qayerda joylashgan?", ["Sitoplazma", "Yadro", "Mitoxondriya", "Ribosom"], 1),
    ("Odam tanasidagi eng katta organ:", ["Jigar", "Yurak", "Teri", "O'pka"], 2),
    ("Hemoglobin qayerda bo'ladi?", ["Leykositlarda", "Eritrositlarda", "Trombositlarda", "Plazmada"], 1),
    ("Insulin qaysi bezdan ajraladi?", ["Qalqonsimon", "Oshqozon osti", "Gipofiz", "Buyrak usti"], 1),
    ("Nafas olishda qaysi gaz shimidadi?", ["CO2", "O2", "N2", "H2"], 1),
    ("Odam yuragida nechta kamera bor?", ["2", "3", "4", "5"], 2),
    ("Fotosintezda qaysi gaz ajraladi?", ["CO2", "O2", "N2", "H2O"], 1),
    ("Hujayra bo'linishining qaysi turi jinsiy?", ["Mitoz", "Meyoz", "Amitoz", "Endositoz"], 1),
    ("Odam miyasining og'irligi taxminan:", ["500 g", "1000 g", "1400 g", "2000 g"], 2),
    ("Vitaminlar qaysi moddalar guruhiga kiradi?", ["Organik", "Anorganik", "Mineral", "Metall"], 0),
    ("Qon guruhlari nechta?", ["2", "3", "4", "5"], 2),
    ("RNK qayerda sintezlanadi?", ["Yadroda", "Ribosomda", "Mitoxondriyada", "Sitoplazmada"], 0),
    ("O'simliklarning suv o'tkazuvchi to'qimasi:", ["Floema", "Ksilema", "Parenhima", "Kollenxima"], 1),
    ("Odam skeleti necha qismdan iborat?", ["2", "3", "4", "5"], 0),
    ("Bakteriyalar qaysi organizmlar guruhiga kiradi?", ["Eukariot", "Prokariot", "Virus", "Zamburug'"], 1),
    ("Odam nerv sistemasining markazi:", ["Yurak", "Miya", "O'pka", "Jigar"], 1),
    ("Genlar qaysi moddadan tuzilgan?", ["Oqsil", "Yog'", "DNK", "Karbohidrat"], 2),
    ("Ovqat hazm qilish qayerdan boshlanadi?", ["Oshqozon", "Og'iz", "Icak", "Qizilo'ngach"], 1),
    ("Odam ko'zining rangli qismi:", ["Ko'z yoshi", "Rangdor parda", "Gavhar", "Shisha tana"], 1),
    ("Hayvonlar hujayrasida yo'q organella:", ["Mitoxondriya", "Xloroplast", "Yadro", "Ribosom"], 1),
]

def generate_biology_question(question_num: int) -> dict:
    """Biologiyadan savol yaratish"""
    question_text, answers, correct_index = BIOLOGY_QUESTIONS_DATA[question_num % len(BIOLOGY_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - KIMYO
# ============================================================================

CHEMISTRY_QUESTIONS_DATA = [
    ("Eng yengil element:", ["Hidrogen", "Geliy", "Uglerod", "Azot"], 0),
    ("Suvning kimyoviy formulasi:", ["H2O", "H3O", "H2O2", "HO"], 0),
    ("Natriy va xlor kombinatsiyasi:", ["NaCl", "Na2Cl", "NaCl2", "Na3Cl"], 0),
    ("Kislorod soni atomlarda (O2):", ["1", "2", "3", "4"], 1),
    ("pH 7 maanosi:", ["Neytral", "Asidik", "Asosiy", "Tuzli"], 0),
    ("Qaysi davlatda metallmasdan element:", ["Helium", "Uglerod", "Tez", "Flos"], 1),
    ("Katalizator vazifasi:", ["Reaksiya tezlashtrish", "Energiya berish", "Haroratni ko'tarish", "Mahsulot tuyinish"], 0),
    ("CO2 to'liq nomi:", ["Uglerod bioksidi", "Uglerod monoksidi", "Uglerod trioksidi", "Uglerod oksidi"], 0),
    ("Ishlashlari asosi:", ["Javob", "Nisbiy atom", "Mol kontseptsiyasi", "Elektron"], 1),
    ("Redoks reaksiyasida:", ["Elektron almashtirilmaydi", "Elektron almashtiriladi", "Iona paydo bo'ladi", "Gaz chiqadi"], 1),
    ("Oltin qaysi belgiga ega?", ["Ag", "Au", "Fe", "Cu"], 1),
    ("Kislota + Asos = ?", ["Tuz + Suv", "Gaz + Tuz", "Metall + Suv", "Oksid + Gaz"], 0),
    ("Mendeleyev jadvalida nechta davr bor?", ["5", "6", "7", "8"], 2),
    ("Temir qaysi belgiga ega?", ["Fe", "Ti", "Te", "Fr"], 0),
    ("Kuchli kislotaga misol:", ["H2SO4", "H2CO3", "CH3COOH", "H2SiO3"], 0),
    ("Metan formulasi:", ["CH4", "C2H6", "C2H4", "C2H2"], 0),
    ("Havoning asosiy komponenti:", ["Kislorod", "Azot", "Uglerod dioksid", "Argon"], 1),
    ("Kumushning belgisi:", ["Au", "Ag", "Cu", "Pt"], 1),
    ("Kaliy qaysi guruhga kiradi?", ["Ishqoriy metallar", "Ishqoriy-yer metallar", "O'tish metallar", "Metallmaslar"], 0),
    ("Etanol formulasi:", ["CH3OH", "C2H5OH", "C3H7OH", "C4H9OH"], 1),
    ("Suv molekulasida nechta atom bor?", ["2", "3", "4", "5"], 1),
    ("Tuz kislota formulasi:", ["HCl", "H2SO4", "HNO3", "H3PO4"], 0),
    ("Kimyoviy boglanishning qaysi turi ionli?", ["NaCl", "H2", "O2", "N2"], 0),
    ("Avogadro soni:", ["6.02x10^23", "3.14x10^23", "6.02x10^22", "9.8x10^23"], 0),
    ("Oltingugurt belgisi:", ["S", "Si", "Se", "Sn"], 0),
    ("Neft qaysi moddalar aralashmasi?", ["Uglevodorodlar", "Metallar", "Tuzlar", "Kislotalar"], 0),
    ("Xlor qaysi guruhga kiradi?", ["Galogenlar", "Ishqoriy metallar", "Inert gazlar", "Xalkogenlar"], 0),
    ("Ozon formulasi:", ["O2", "O3", "O4", "O"], 1),
    ("Atom yadrosi nimadan tuzilgan?", ["Proton va neytron", "Elektron va proton", "Neytron va elektron", "Faqat proton"], 0),
    ("Kalsiy qaysi belgiga ega?", ["K", "Ca", "Cl", "Co"], 1),
]

def generate_chemistry_question(question_num: int) -> dict:
    """Kimyodan savol yaratish"""
    question_text, answers, correct_index = CHEMISTRY_QUESTIONS_DATA[question_num % len(CHEMISTRY_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - O'ZBEK TARIXI
# ============================================================================

HISTORY_QUESTIONS_DATA = [
    ("Tamerlan kimdir?", ["Hunhuza", "Amir Temur", "Babur", "Shoibonixon"], 1),
    ("Bukhara davlati asosi:", ["1388", "1425", "1501", "1480"], 2),
    ("Amir Temur qaysi shahardan?", ["Samarqand", "Bukhara", "Khiva", "Kokand"], 0),
    ("Davlat o'zbekiston ne vaqt tuzilgan?", ["1925", "1945", "1991", "2000"], 2),
    ("O'zbekiston poytaxti:", ["Samarqand", "Tashkent", "Bukhara", "Khiva"], 1),
    ("Ilkhon davlati qaysi muddat?", ["10-asrda", "13-asrda", "15-asrda", "20-asrda"], 1),
    ("Temurid davlatining asosiy sanoatkori:", ["Temur", "Mirza", "Babur", "Ali Shir Nava'i"], 3),
    ("Xiva xonligi qaysi vaqtga taalluqli?", ["1512", "1600", "1800", "1900"], 0),
    ("O'zbekiston mustaqilligi olingan yil:", ["1989", "1991", "1992", "1993"], 1),
    ("Qipchaq stepi qaysi xanlik taronasi?", ["Bukhara", "Kokand", "Khiva", "Kashghar"], 2),
    ("Amir Temur tug'ilgan yil:", ["1336", "1340", "1350", "1360"], 0),
    ("Ulug'bek qaysi sohada mashhur?", ["Astronomiya", "Tibbiyot", "Adabiyot", "Harbiy"], 0),
    ("Kokand xonligi qachon tashkil topgan?", ["1709", "1750", "1800", "1850"], 0),
    ("Bobur qaysi davlatni asos solgan?", ["Movarounnahrni", "Boburiylar davlatini", "Xiva xonligini", "Buxoro amirligini"], 1),
    ("O'zbekiston SSR qachon tashkil topgan?", ["1920", "1924", "1930", "1936"], 1),
    ("Registon maydoni qaysi shaharda?", ["Buxoro", "Samarqand", "Xiva", "Toshkent"], 1),
    ("Jaloliddin Manguberdi kim?", ["Shoir", "Sarkarda", "Olim", "Tabib"], 1),
    ("O'zbekiston bayrog'i nechta rangdan iborat?", ["2", "3", "4", "5"], 2),
    ("Mustaqillik kuni:", ["1-sentabr", "8-dekabr", "21-mart", "9-may"], 0),
    ("Abu Ali ibn Sino qaysi sohada mashhur?", ["Astronomiya", "Tibbiyot", "Adabiyot", "Matematika"], 1),
    ("Samarqand qaysi asrda poytaxt bo'lgan?", ["12-asr", "14-asr", "16-asr", "18-asr"], 1),
    ("Al-Xorazmiy qaysi fanda mashhur?", ["Tibbiyot", "Kimyo", "Matematika", "Falsafa"], 2),
    ("Toshkent metro qachon ochilgan?", ["1970", "1977", "1980", "1985"], 1),
    ("O'zbekiston aholisi qancha (taxminan)?", ["25 mln", "30 mln", "36 mln", "40 mln"], 2),
    ("Buxoro shahri necha yillik tarixga ega?", ["1000", "1500", "2000", "2500"], 3),
    ("Navruz bayrami qachon nishonlanadi?", ["1-yanvar", "8-mart", "21-mart", "1-may"], 2),
    ("Ahmad al-Farg'oniy qaysi sohada mashhur?", ["Astronomiya", "Tibbiyot", "Adabiyot", "Harbiy"], 0),
    ("O'zbekiston qaysi tashkilotga a'zo?", ["BMT", "NATO", "Yevropa Ittifoqi", "ASEAN"], 0),
    ("Islom Karimov kim?", ["Shoir", "Birinchi prezident", "Sarkarda", "Olim"], 1),
    ("O'zbekiston nechta viloyatga bo'lingan?", ["10", "12", "14", "16"], 1),
]

def generate_history_question(question_num: int) -> dict:
    """O'zbek tarihidan savol yaratish"""
    question_text, answers, correct_index = HISTORY_QUESTIONS_DATA[question_num % len(HISTORY_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# ============================================================================
# DINAMIK SAVOLLAR GENERATORI - JAHON TARIXI
# ============================================================================

WORLD_HISTORY_QUESTIONS_DATA = [
    ("Qaysi yil Birinchi Jahon Urushi boshlandi?", ["1914", "1915", "1916", "1917"], 0),
    ("Ikkinchi Jahon Urushi yakunlandi:", ["1945", "1946", "1944", "1947"], 0),
    ("Amerika mustaqilligi olingan yil:", ["1775", "1776", "1777", "1778"], 1),
    ("Frantsuz Inqilob yili:", ["1789", "1790", "1791", "1792"], 0),
    ("Qaysi davlat Kolumbni topdi?", ["Ispaniya", "Italiya", "Frantsiya", "Angliya"], 0),
    ("Marko Polo oraliqi:", ["13-asrda", "14-asrda", "15-asrda", "16-asrda"], 0),
    ("Qaysi davlat rub'i va bukit sharafi?", ["Inglaterа", "Frantsiya", "Ispaniya", "Gollandiya"], 0),
    ("Ne'me Inqilob:", ["1760", "1780", "1800", "1850"], 0),
    ("Renessans davri:", ["14-17", "10-13", "18-19", "20-21"], 0),
    ("Qumri sakshisi Kim?", ["Leon", "Rosa", "Maria", "Julia"], 0),
    ("Berlin devori qachon qulab tushgan?", ["1987", "1989", "1991", "1993"], 1),
    ("SSSR qachon tarqatilgan?", ["1989", "1990", "1991", "1992"], 2),
    ("Buyuk Britaniya qirolichalari orasida eng uzoq hukmronlik qilgan:", ["Viktoriya", "Yelizaveta I", "Yelizaveta II", "Meri"], 2),
    ("Qadimgi Misrdagi eng mashhur inshoot:", ["Kolizey", "Piramidalar", "Partenon", "Toj Mahal"], 1),
    ("Napolion Bonaparte qaysi davlat rahbari bo'lgan?", ["Angliya", "Germaniya", "Frantsiya", "Italiya"], 2),
    ("Rim imperiyasi qachon qulagan?", ["376-yil", "410-yil", "476-yil", "500-yil"], 2),
    ("Xitoy buyuk devori qaysi asrda qurilgan?", ["3-asr mil.av.", "1-asr mil.av.", "5-asr", "10-asr"], 0),
    ("BMT qachon tashkil topgan?", ["1943", "1945", "1947", "1950"], 1),
    ("Hindiston mustaqilligi olingan yil:", ["1945", "1947", "1949", "1950"], 1),
    ("Kolumb Amerikani qachon kashf etgan?", ["1490", "1492", "1494", "1496"], 1),
    ("Birinchi Jahon Urushi qachon tugagan?", ["1916", "1917", "1918", "1919"], 2),
    ("Qadimgi Yunonistonda demokratiya qaysi shaharda paydo bo'lgan?", ["Sparta", "Afina", "Korinfiya", "Fivi"], 1),
    ("'Sovuq urush' qaysi davlatlar orasida bo'lgan?", ["AQSh va SSSR", "Angliya va Frantsiya", "Xitoy va Yaponiya", "Germaniya va Italiya"], 0),
    ("Yaponiya qaysi voqeadan keyin taslim bo'lgan?", ["Stalingrad jangi", "Atom bombasi", "Normandiya", "Berlin qulashi"], 1),
    ("Misrni kim boshqargan? (qadim)", ["Qirollar", "Fir'avnlar", "Imperatorlar", "Sultonlar"], 1),
    ("Leonardo da Vinchi qaysi davlatdan?", ["Frantsiya", "Ispaniya", "Italiya", "Germaniya"], 2),
    ("AQSh birinchi prezidenti:", ["Adams", "Jeferson", "Linkoln", "Vashington"], 3),
    ("Titanic halokati qachon bo'lgan?", ["1910", "1912", "1914", "1916"], 1),
    ("Kubadagi inqilob yili:", ["1955", "1959", "1962", "1965"], 1),
    ("Suez kanali qachon ochilgan?", ["1849", "1859", "1869", "1879"], 2),
]

def generate_world_history_question(question_num: int) -> dict:
    """Jahon tarihidan savol yaratish"""
    question_text, answers, correct_index = WORLD_HISTORY_QUESTIONS_DATA[question_num % len(WORLD_HISTORY_QUESTIONS_DATA)]
    
    return {
        "id": question_num,
        "question": f"❓ Savol {question_num + 1}/10\n\n{question_text}",
        "answers": answers,
        "correct": correct_index
    }


# SubjectEnum ni AI uchun fan kalitiga o'tkazish
SUBJECT_TO_AI_KEY = {
    SubjectEnum.MATH: "matematika",
    SubjectEnum.ENGLISH: "ingliz_tili",
    SubjectEnum.UZBEK: "ona_tili",
    SubjectEnum.LITERATURE: "adabiyot",
    SubjectEnum.BIOLOGY: "biologiya",
    SubjectEnum.CHEMISTRY: "kimyo",
    SubjectEnum.HISTORY: "tarix",
    SubjectEnum.WORLD_HISTORY: "jahon_tarix",
}


def generate_fallback_questions(subject: SubjectEnum, difficulty: DifficultyEnum = DifficultyEnum.MEDIUM) -> List[dict]:
    """Zaxira savollar - AI ishlamasa ishlatiladigan hardcoded savollar"""
    questions = []
    
    if subject == SubjectEnum.MATH:
        if difficulty == DifficultyEnum.EASY:
            for i in range(10):
                questions.append(generate_math_easy(i))
        elif difficulty == DifficultyEnum.HARD:
            for i in range(10):
                questions.append(generate_math_hard(i))
        else:  # MEDIUM
            for i in range(3):
                questions.append(generate_math_easy(i))
            for i in range(3, 7):
                questions.append(generate_math_medium(i))
            for i in range(7, 10):
                questions.append(generate_math_hard(i))
    
    else:
        data_map = {
            SubjectEnum.ENGLISH: (ENGLISH_QUESTIONS_DATA, generate_english_question),
            SubjectEnum.UZBEK: (UZBEK_QUESTIONS_DATA, generate_uzbek_question),
            SubjectEnum.LITERATURE: (LITERATURE_QUESTIONS_DATA, generate_literature_question),
            SubjectEnum.BIOLOGY: (BIOLOGY_QUESTIONS_DATA, generate_biology_question),
            SubjectEnum.CHEMISTRY: (CHEMISTRY_QUESTIONS_DATA, generate_chemistry_question),
            SubjectEnum.HISTORY: (HISTORY_QUESTIONS_DATA, generate_history_question),
            SubjectEnum.WORLD_HISTORY: (WORLD_HISTORY_QUESTIONS_DATA, generate_world_history_question),
        }
        
        data_list, generator_func = data_map[subject]
        selected_indices = random.sample(range(len(data_list)), 10)
        
        for i, idx in enumerate(selected_indices):
            question = generator_func(idx)
            question["id"] = i
            question["question"] = f"❓ Savol {i + 1}/10\n\n{data_list[idx][0]}"
            questions.append(question)
    
    # Javoblarni aralashtirib qo'yish
    if subject != SubjectEnum.MATH:
        for question in questions:
            answers = question["answers"]
            correct_answer = answers[question["correct"]]
            random.shuffle(answers)
            question["answers"] = answers
            question["correct"] = answers.index(correct_answer)
    
    return questions


async def generate_test_questions(subject: SubjectEnum, difficulty: DifficultyEnum = DifficultyEnum.MEDIUM) -> List[dict]:
    """AI yordamida savollar yaratish. Muvaffaqiyatsiz bo'lsa zaxira savollardan foydalanish."""
    
    # AI orqali savol generatsiya qilib ko'rish
    ai_key = SUBJECT_TO_AI_KEY.get(subject)
    if ai_key:
        logger.info(f"🤖 AI savol generatsiya qilmoqda: {subject.value}...")
        ai_questions = await generate_ai_questions(ai_key, count=10)
        if ai_questions:
            logger.info(f"✅ AI {len(ai_questions)} ta savol yaratdi!")
            return ai_questions
        else:
            logger.warning(f"⚠️ AI ishlamadi, zaxira savollardan foydalanilmoqda...")
    
    # Fallback - zaxira savollar
    return generate_fallback_questions(subject, difficulty)


# ============================================================================
# FOYDALANUVCHILAR MA'LUMOTLARI OMBORI
# ============================================================================

# Foydalanuvchilar progressini saqlash uchun lug'at
# Struktura: {user_id: {"subject": SubjectEnum, "current_question": int, "correct_answers": int, "questions": list}}
user_sessions: Dict[int, dict] = {}


# ============================================================================
# KLAVIATURALAR
# ============================================================================

def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Asosiy Reply klaviaturasini yaratish"""
    keyboard = [
        [KeyboardButton(text="🎓 Fanni tanlash")],
        [KeyboardButton(text="❓ Yordam")],
        [KeyboardButton(text="👤 Muallif haqida")]
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        input_field_placeholder="Harakatni tanlang..."
    )


def get_subjects_keyboard() -> InlineKeyboardMarkup:
    """Fanlarni tanlash uchun Inline klaviaturasini yaratish"""
    buttons = []
    
    for subject_enum, subject_data in SUBJECTS.items():
        callback_data = SubjectCallback(subject=subject_enum)
        buttons.append([
            InlineKeyboardButton(
                text=subject_data["name"],
                callback_data=callback_data.pack()
            )
        ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_difficulty_keyboard(subject: SubjectEnum) -> InlineKeyboardMarkup:
    """Qiyinlik darajasini tanlash uchun Inline klaviaturasini yaratish"""
    buttons = [
        [
            InlineKeyboardButton(
                text="🟢 Oson",
                callback_data=DifficultyCallback(subject=subject, difficulty=DifficultyEnum.EASY).pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="🟡 O'rta",
                callback_data=DifficultyCallback(subject=subject, difficulty=DifficultyEnum.MEDIUM).pack()
            )
        ],
        [
            InlineKeyboardButton(
                text="🔴 Qiyin",
                callback_data=DifficultyCallback(subject=subject, difficulty=DifficultyEnum.HARD).pack()
            )
        ]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_question_keyboard(question: dict, question_id: int) -> InlineKeyboardMarkup:
    """Savol uchun javob variantlari bilan Inline klaviaturasini yaratish"""
    buttons = []
    
    for idx, answer in enumerate(question["answers"]):
        is_correct = (idx == question["correct"])
        callback_data = QuestionCallback(
            question_id=question_id,
            answer_id=idx,
            is_correct=is_correct
        )
        buttons.append([
            InlineKeyboardButton(
                text=answer,
                callback_data=callback_data.pack()
            )
        ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


# ============================================================================
# BUYRUQLAR ISHLOVCHILARI
# ============================================================================

@dp.message(Command("start"))
async def cmd_start(message: Message):
    """Buyruq /start ishlovchisi - salomlashish va asosiy menyuni ko'rsatish"""
    user = message.from_user
    logger.info(f"📌 /start buyrug'i - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    welcome_text = (
        "👋 <b>Ko'p Fanli Test Botiga xush kelibsiz!</b>\n\n"
        "Men sizning turli fanlar bo'yicha bilimingizni tekshirishga yordam beraman.\n"
        "Har bir test 10 ta savoldan iborat.\n\n"
        "Quyidagi fanlardan birini tanlang 👇"
    )
    
    await message.answer(
        welcome_text,
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


@dp.message(F.text == "🎓 Fanni tanlash")
async def button_select_subject(message: Message):
    """'Fanni tanlash' tugmasi ishlovchisi"""
    user = message.from_user
    logger.info(f"🔘 '🎓 Fanni tanlash' tugmasi bosildi - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    await message.answer(
        "📚 <b>Qaysi fanni tanlaysiz?</b>",
        reply_markup=get_subjects_keyboard(),
        parse_mode="HTML"
    )


@dp.message(F.text == "❓ Yordam")
async def button_help(message: Message):
    """'Yordam' tugmasi ishlovchisi"""
    user = message.from_user
    logger.info(f"🔘 '❓ Yordam' tugmasi bosildi - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    help_text = (
        "📚 <b>Botdan foydalanish bo'yicha ko'rsatma</b>\n\n"
        "<b>Testni qanday topshirish:</b>\n"
        "1️⃣ '🎓 Fanni tanlash' tugmasini bosing\n"
        "2️⃣ Fanni tanlab, testni boshlang\n"
        "3️⃣ Sizga 10 ta savol beriladi\n"
        "4️⃣ Har bir savol uchun 4 ta javob variantidan birini tanlang\n"
        "5️⃣ Javob tanlaganingizdan keyin to'g'ri yoki noto'g'ri ekanligini ko'rasiz\n"
        "6️⃣ 10-savoldan keyin umumiy natijangizni olasiz\n\n"
        "<b>Mavjud fanlar:</b>\n"
        "📐 Matematika\n"
        "🇬🇧 Ingliz Tili\n"
        "🇺🇿 Ona Tili\n"
        "📚 Adabiyot\n"
        "🧬 Biologiya\n"
        "⚗️ Kimyo\n"
        "📜 O'zbek Tarixi\n"
        "🌍 Jahon Tarixi\n\n"
        "Omad! 🍀"
    )
    
    await message.answer(help_text, parse_mode="HTML")


@dp.message(F.text == "👤 Muallif haqida")
async def button_about(message: Message):
    """'Muallif haqida' tugmasi ishlovchisi"""
    user = message.from_user
    logger.info(f"🔘 '👤 Muallif haqida' tugmasi bosildi - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    about_text = (
        "👨‍💻 <b>Bot yaratuvchisi haqida</b>\n\n"
        "Ushbu bot turli fanlar bo'yicha o'rganishga yordam berish "
        "va bilimlarni o'yin shaklida tekshirish uchun yaratilgan.\n\n"
        "<b>Texnologiyalar:</b>\n"
        "• Python 3.x\n"
        "• aiogram 3.24 (Telegram Bot Framework)\n"
        "• Asinxron dasturlash\n\n"
        "<b>Imkoniyatlar:</b>\n"
        "✅ 8 ta turli fan\n"
        "✅ Har safar yangi 10 ta savol\n"
        "✅ Tezkor javob qaytarish\n"
        "✅ Natijalarni hisoblash\n"
        "✅ Qulay interfeys\n\n"
        "Versiya: 3.0 (Ko'p Fanli)\n"
        "Yil: 2026"
    )
    
    await message.answer(about_text, parse_mode="HTML")


# ============================================================================
# FAN TANLASH
# ============================================================================

@dp.callback_query(SubjectCallback.filter())
async def select_subject(callback: CallbackQuery, callback_data: SubjectCallback):
    """Fan tanlash ishlovchisi - qiyinlik darajasini so'rash"""
    user = callback.from_user
    subject = callback_data.subject
    
    logger.info(f"🎓 Fan tanlandi: {subject} - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    await callback.answer()
    
    subject_name = SUBJECTS[subject]["name"]
    difficulty_text = (
        f"🎯 <b>{subject_name} tanlandi!</b>\n\n"
        f"📊 <b>Qiyinlik darajasini tanlang:</b>\n\n"
        f"🟢 <b>Oson</b> - Tayyorovchi uchun\n"
        f"🟡 <b>O'rta</b> - Standart darajada\n"
        f"🔴 <b>Qiyin</b> - Chuqur bilim uchun"
    )
    
    keyboard = get_difficulty_keyboard(subject)
    await callback.message.edit_text(difficulty_text, reply_markup=keyboard, parse_mode="HTML")


@dp.callback_query(DifficultyCallback.filter())
async def select_difficulty(callback: CallbackQuery, callback_data: DifficultyCallback):
    """Qiyinlik darajasini tanlash ishlovchisi"""
    user_id = callback.from_user.id
    user = callback.from_user
    subject = callback_data.subject
    difficulty = callback_data.difficulty
    
    logger.info(f"⚡ Qiyinlik tanlandi: {difficulty} ({subject}) - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    await callback.answer()
    
    await start_test(callback.message, user_id, subject, difficulty)


# ============================================================================
# TEST LOGIKASI
# ============================================================================

async def start_test(message: Message, user_id: int, subject: SubjectEnum, difficulty: DifficultyEnum = DifficultyEnum.MEDIUM):
    """Foydalanuvchi uchun yangi testni boshlash"""
    user = message.from_user
    
    logger.info(f"🎯 Test boshlandi: {subject} ({difficulty}) - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    # Foydalanuvchiga yuklanish xabarini yuborish
    loading_msg = await message.reply("🤖 AI savollarni tayyorlamoqda... Kuting...", parse_mode="HTML")
    
    # Yangi savollar to'plamini yaratish (AI yordamida)
    questions = await generate_test_questions(subject, difficulty)
    
    # Yuklanish xabarini o'chirish
    try:
        await loading_msg.delete()
    except Exception:
        pass
    
    # Foydalanuvchi sessiyasini boshlash
    user_sessions[user_id] = {
        "subject": subject,
        "current_question": 0,
        "correct_answers": 0,
        "questions": questions
    }
    
    subject_name = SUBJECTS[subject]["name"]
    start_text = (
        f"🎯 <b>Test boshlandi!</b>\n\n"
        f"Mavzu: {subject_name}\n"
        f"Sizga 10 ta savol beriladi.\n"
        f"Taklif etilgan variantlardan to'g'ri javobni tanlang.\n\n"
        f"Omad! 🚀"
    )
    
    await message.reply(start_text, parse_mode="HTML")
    
    # Birinchi savolni yuborish
    await send_question(user_id, 0)


async def send_question(user_id: int, question_id: int):
    """Foydalanuvchiga savolni yuborish"""
    session = user_sessions[user_id]
    question = session["questions"][question_id]
    keyboard = get_question_keyboard(question, question_id)
    
    await bot.send_message(
        chat_id=user_id,
        text=question["question"],
        reply_markup=keyboard
    )


# ============================================================================
# CALLBACK SO'ROVLAR (SAVOLLARGA JAVOBLAR)
# ============================================================================

@dp.callback_query(QuestionCallback.filter())
async def process_answer(callback: CallbackQuery, callback_data: QuestionCallback):
    """Savollarga javoblar ishlovchisi"""
    user_id = callback.from_user.id
    user = callback.from_user
    
    # Faol sessiya borligini tekshirish
    if user_id not in user_sessions:
        await callback.answer(
            "❌ Sessiya tugadi. Testni qaytadan boshlang!",
            show_alert=False
        )
        return
    
    session = user_sessions[user_id]
    
    # Foydalanuvchi joriy savolga javob berayotganini tekshirish
    if callback_data.question_id != session["current_question"]:
        await callback.answer(
            "⚠️ Bu savol allaqachon o'tkazilgan!",
            show_alert=False
        )
        return
    
    # To'g'ri javoblar hisoblagichini yangilash
    current_question = session["questions"][callback_data.question_id]
    if callback_data.is_correct:
        session["correct_answers"] += 1
        alert_text = "✅ To'g'ri! Ajoyib!"
        logger.info(f"✅ To'g'ri javob - Savol {callback_data.question_id + 1}/10 - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    else:
        correct_answer = current_question["answers"][current_question["correct"]]
        alert_text = f"❌ Noto'g'ri!\nTo'g'ri javob: {correct_answer}"
        logger.info(f"❌ Noto'g'ri javob - Savol {callback_data.question_id + 1}/10 - Foydalanuvchi: {user.full_name} (ID: {user.id})")
    
    # Pop-up xabarni ko'rsatish
    await callback.answer(alert_text, show_alert=False)
    
    # Keyingi savolga o'tish
    session["current_question"] += 1
    
    # Yana savollar borligini tekshirish
    if session["current_question"] < 10:
        # Keyingi savolni yuborish
        await send_question(user_id, session["current_question"])
    else:
        # Test tugadi - natijalarni ko'rsatish
        await show_results(user_id)


async def show_results(user_id: int):
    """Test natijalarini ko'rsatish"""
    session = user_sessions[user_id]
    subject = session.get("subject", SubjectEnum.MATH)
    subject_name = SUBJECTS[subject]["name"]
    correct = session["correct_answers"]
    total = 10
    percentage = (correct / total) * 100
    
    # Natijaga qarab xabarni aniqlash
    if percentage == 100:
        emoji = "🏆"
        message = "Ajoyib! Barcha savollarga to'g'ri javob berdingiz!"
        recommendation = "Siz - daho! 🌟"
    elif percentage >= 80:
        emoji = "🎉"
        message = "A'lo! Juda yaxshi natija!"
        recommendation = "Shunday davom eting! 💪"
    elif percentage >= 60:
        emoji = "👍"
        message = "Yaxshi! Yomon emas!"
        recommendation = "Yana bir oz mashq qiling va mukammal bo'ladi! 📚"
    elif percentage >= 40:
        emoji = "📖"
        message = "Yomon emas!"
        recommendation = "Materialni takrorlashni va qayta urinib ko'rishni tavsiya qilaman! 🎯"
    else:
        emoji = "💪"
        message = "Xafa bo'lmang!"
        recommendation = "Mashq sizni kuchli qiladi! Yana urinib ko'ring! 🚀"
    
    results_text = (
        f"{emoji} <b>Test tugadi!</b>\n\n"
        f"Mavzu: {subject_name}\n"
        f"📊 <b>Sizning natijangiz:</b>\n"
        f"To'g'ri javoblar: {correct} / {total}\n"
        f"Foiz: {percentage:.1f}%\n\n"
        f"💬 {message}\n"
        f"{recommendation}\n\n"
        f"Yana urinib ko'rmoqchimisiz? '🎓 Fanni tanlash' tugmasini bosing!"
    )
    
    await bot.send_message(
        chat_id=user_id,
        text=results_text,
        parse_mode="HTML"
    )
    
    # Natijalarni logga yozish
    user_info = await bot.get_chat(user_id)
    logger.info(f"🏁 Test tugadi - Mavzu: {subject} - Natija: {correct}/10 ({percentage:.1f}%) - Foydalanuvchi: {user_info.full_name} (ID: {user_id})")
    
    # Foydalanuvchi sessiyasini o'chirish
    del user_sessions[user_id]


# ============================================================================
# BOTNI ISHGA TUSHIRISH
# ============================================================================

async def main():
    """Botni ishga tushirish uchun asosiy funksiya"""
    logger.info("Bot ishga tushmoqda...")
    
    try:
        # Webhooklarni o'chirish (agar bo'lsa)
        await bot.delete_webhook(drop_pending_updates=True)
        
        # Pollingni boshlash
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Bot xatosi: {e}")
        raise
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot foydalanuvchi tomonidan to'xtatildi")
    except Exception as e:
        logger.critical(f"Bot ishlatishda kritik xato: {e}")
        print(f"\n❌ Bot ishga tushmadi!")
        print(f"Savol: {e}")
        print(f"\nEchim: .env faylidagi BOT_TOKEN to'g'ri ekanligini tekshiring!")
        print(f"Haqiqiy token olish uchun @BotFather ga /newbot yuboring.")

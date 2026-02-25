"""
AI Savol Generatori - Google Gemini API yordamida
Har bir fan uchun dinamik, tasodifiy savollar yaratish
"""

import json
import logging
import random
from typing import List, Optional

import google.generativeai as genai

import config

logger = logging.getLogger(__name__)

# Gemini API sozlamalari
if config.GEMINI_API_KEY:
    genai.configure(api_key=config.GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash')
else:
    model = None

# Fan nomlari (o'zbek tilida prompt uchun)
SUBJECT_NAMES = {
    "matematika": "Matematika (arifmetika, algebra, geometriya)",
    "ingliz_tili": "Ingliz tili (grammatika, leksika, so'z ma'nolari)",
    "ona_tili": "O'zbek tili (grammatika, so'z turkumlari, imlo qoidalari)",
    "adabiyot": "O'zbek adabiyoti (yozuvchilar, asarlar, adabiy turlar)",
    "biologiya": "Biologiya (hujayra, odam anatomiyasi, o'simliklar, hayvonot)",
    "kimyo": "Kimyo (elementlar, formulalar, reaksiyalar, Mendeleyev jadvali)",
    "tarix": "O'zbekiston tarixi (davlatlar, shaxslar, sanalar, voqealar)",
    "jahon_tarix": "Jahon tarixi (urushlar, davlatlar, kashfiyotlar, sanalar)",
}


async def generate_ai_questions(subject_key: str, count: int = 10) -> Optional[List[dict]]:
    """
    Gemini AI yordamida savollar generatsiya qilish.
    
    Args:
        subject_key: Fan kaliti (masalan, "matematika", "ingliz_tili")
        count: Savollar soni (default 10)
    
    Returns:
        Savollar ro'yxati yoki None (xato bo'lsa)
    """
    if model is None:
        logger.warning("Gemini model mavjud emas. API kalit tekshiring.")
        return None
    
    subject_name = SUBJECT_NAMES.get(subject_key, subject_key)
    
    prompt = f"""Sen o'zbek tilida test savollari yaratuvchi mutaxassissan.

Menga {subject_name} fanidan {count} ta test savoli yarat.

Qoidalar:
1. Har bir savolda 4 ta javob varianti bo'lsin (A, B, C, D)
2. Faqat 1 ta to'g'ri javob bo'lsin
3. Savollar turli mavzulardan bo'lsin, takrorlanmasin
4. Savollar o'rta qiyinlikda bo'lsin
5. Javoblar aniq va qisqa bo'lsin
6. Savollar o'zbek tilida bo'lsin

Javobni FAQAT quyidagi JSON formatda ber, boshqa hech narsa yozma:

[
  {{
    "question": "Savol matni",
    "answers": ["Javob A", "Javob B", "Javob C", "Javob D"],
    "correct": 0
  }}
]

"correct" - bu to'g'ri javobning indeksi (0 dan 3 gacha).
Faqat JSON qaytar, boshqa matn yozma."""

    try:
        response = await model.generate_content_async(prompt)
        
        # Javobdan JSON ni ajratib olish
        text = response.text.strip()
        
        # Markdown code block ichida bo'lishi mumkin
        if text.startswith("```"):
            # ```json ... ``` ni olib tashlash
            lines = text.split("\n")
            text = "\n".join(lines[1:-1])
        
        questions_data = json.loads(text)
        
        if not isinstance(questions_data, list) or len(questions_data) < count:
            logger.warning(f"AI javobida savollar soni yetarli emas: {len(questions_data)}")
            return None
        
        # Formatni tekshirish va to'g'rilash
        formatted_questions = []
        for i, q in enumerate(questions_data[:count]):
            if not all(key in q for key in ["question", "answers", "correct"]):
                logger.warning(f"Savol #{i+1} formati noto'g'ri, o'tkazildi")
                continue
            
            if not isinstance(q["answers"], list) or len(q["answers"]) != 4:
                continue
                
            correct_idx = int(q["correct"])
            if correct_idx < 0 or correct_idx > 3:
                correct_idx = 0
            
            formatted_questions.append({
                "id": i,
                "question": f"❓ Savol {i + 1}/{count}\n\n{q['question']}",
                "answers": q["answers"],
                "correct": correct_idx
            })
        
        if len(formatted_questions) < count:
            logger.warning(f"Faqat {len(formatted_questions)} ta savol yaratildi ({count} kerak edi)")
            return None
        
        # Javob tartibini aralashtirish
        for question in formatted_questions:
            answers = question["answers"]
            correct_answer = answers[question["correct"]]
            random.shuffle(answers)
            question["answers"] = answers
            question["correct"] = answers.index(correct_answer)
        
        logger.info(f"✅ AI {len(formatted_questions)} ta savol generatsiya qildi ({subject_key})")
        return formatted_questions
        
    except json.JSONDecodeError as e:
        logger.error(f"AI javobini JSON parse qilishda xato: {e}")
        return None
    except Exception as e:
        logger.error(f"AI savol generatsiyasida xato: {e}")
        return None

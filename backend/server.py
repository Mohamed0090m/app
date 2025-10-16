from fastapi import FastAPI, APIRouter
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class QuizAnswer(BaseModel):
    model_config = ConfigDict(extra="ignore")
    quiz_id: int | str
    user_answer: str
    is_correct: bool
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# Educational Content Data
OBLIGATIONS_DATA = {
    "fr": [
        {"id": 1, "title": "Takbir d'ouverture (Allahu Akbar)", "description": "Dire 'Allahu Akbar' pour commencer la prière", "icon": "🤲"},
        {"id": 2, "title": "Se tenir debout (Qiyam)", "description": "Se tenir debout pendant la prière si on en est capable", "icon": "🧍"},
        {"id": 3, "title": "Réciter la Fatiha", "description": "Réciter la sourate Al-Fatiha dans chaque unité de prière", "icon": "📖"},
        {"id": 4, "title": "L'inclinaison (Ruku')", "description": "S'incliner en disant 'Subhana Rabbiyal Adhim'", "icon": "🙇"},
        {"id": 5, "title": "Se redresser du Ruku'", "description": "Se relever et dire 'Sami Allahu liman hamidah'", "icon": "🧍"},
        {"id": 6, "title": "La prosternation (Sujood)", "description": "Se prosterner deux fois en disant 'Subhana Rabbiyal A'la'", "icon": "🕌"},
        {"id": 7, "title": "S'asseoir entre les deux prosternations", "description": "S'asseoir entre les deux prosternations", "icon": "💺"},
        {"id": 8, "title": "Le Tachahoud final", "description": "Réciter le Tachahoud dans la dernière unité", "icon": "🤲"},
        {"id": 9, "title": "La prière sur le Prophète (Salat Ibrahimiya)", "description": "Invoquer les bénédictions sur le Prophète Muhammad ﷺ", "icon": "💫"},
        {"id": 10, "title": "Les salutations finales (Taslim)", "description": "Dire 'Assalamu alaykum wa rahmatullah' à droite et à gauche", "icon": "👋"}
    ],
    "en": [
        {"id": 1, "title": "Opening Takbir (Allahu Akbar)", "description": "Say 'Allahu Akbar' to begin the prayer", "icon": "🤲"},
        {"id": 2, "title": "Standing (Qiyam)", "description": "Stand during prayer if able", "icon": "🧍"},
        {"id": 3, "title": "Recite Al-Fatiha", "description": "Recite Surah Al-Fatiha in each prayer unit", "icon": "📖"},
        {"id": 4, "title": "Bowing (Ruku')", "description": "Bow while saying 'Subhana Rabbiyal Adhim'", "icon": "🙇"},
        {"id": 5, "title": "Standing from Ruku'", "description": "Stand up and say 'Sami Allahu liman hamidah'", "icon": "🧍"},
        {"id": 6, "title": "Prostration (Sujood)", "description": "Prostrate twice saying 'Subhana Rabbiyal A'la'", "icon": "🕌"},
        {"id": 7, "title": "Sitting between prostrations", "description": "Sit between the two prostrations", "icon": "💺"},
        {"id": 8, "title": "Final Tashahud", "description": "Recite Tashahud in the last unit", "icon": "🤲"},
        {"id": 9, "title": "Prayer on the Prophet (Salat Ibrahimiya)", "description": "Invoke blessings upon Prophet Muhammad ﷺ", "icon": "💫"},
        {"id": 10, "title": "Final Salutations (Taslim)", "description": "Say 'Assalamu alaykum wa rahmatullah' right and left", "icon": "👋"}
    ],
    "ar": [
        {"id": 1, "title": "تكبيرة الإحرام (الله أكبر)", "description": "قول 'الله أكبر' لبدء الصلاة", "icon": "🤲"},
        {"id": 2, "title": "القيام", "description": "الوقوف في الصلاة إذا كان المصلي قادراً", "icon": "🧍"},
        {"id": 3, "title": "قراءة الفاتحة", "description": "قراءة سورة الفاتحة في كل ركعة", "icon": "📖"},
        {"id": 4, "title": "الركوع", "description": "الانحناء مع قول 'سبحان ربي العظيم'", "icon": "🙇"},
        {"id": 5, "title": "الاعتدال من الركوع", "description": "الوقوف وقول 'سمع الله لمن حمده'", "icon": "🧍"},
        {"id": 6, "title": "السجود", "description": "السجود مرتين مع قول 'سبحان ربي الأعلى'", "icon": "🕌"},
        {"id": 7, "title": "الجلوس بين السجدتين", "description": "الجلوس بين السجدتين", "icon": "💺"},
        {"id": 8, "title": "التشهد الأخير", "description": "قراءة التشهد في الركعة الأخيرة", "icon": "🤲"},
        {"id": 9, "title": "الصلاة الإبراهيمية", "description": "الصلاة على النبي محمد ﷺ", "icon": "💫"},
        {"id": 10, "title": "التسليم", "description": "قول 'السلام عليكم ورحمة الله' يميناً ويساراً", "icon": "👋"}
    ]
}

SUNAN_DATA = {
    "fr": [
        {"id": 1, "category": "Avant la prière", "title": "Lever les mains lors du Takbir", "description": "Lever les mains jusqu'aux épaules ou aux oreilles"},
        {"id": 2, "category": "Pendant la prière", "title": "Placer la main droite sur la gauche", "description": "Poser la main droite sur la main gauche sur la poitrine"},
        {"id": 3, "category": "Pendant la prière", "title": "Réciter une sourate après Al-Fatiha", "description": "Réciter une autre sourate du Coran après Al-Fatiha"},
        {"id": 4, "category": "Pendant la prière", "title": "Dire 'Amin' après Al-Fatiha", "description": "Dire 'Amin' après avoir récité Al-Fatiha"},
        {"id": 5, "category": "Pendant le Ruku'", "title": "Répéter le Tasbih 3 fois", "description": "Dire 'Subhana Rabbiyal Adhim' trois fois ou plus"},
        {"id": 6, "category": "Pendant le Sujood", "title": "Répéter le Tasbih 3 fois", "description": "Dire 'Subhana Rabbiyal A'la' trois fois ou plus"},
        {"id": 7, "category": "Après la prière", "title": "Réciter les Adhkar", "description": "Réciter les invocations après la prière"},
        {"id": 8, "category": "Après la prière", "title": "Dire 'Astaghfirullah' 3 fois", "description": "Demander pardon à Allah trois fois"}
    ],
    "en": [
        {"id": 1, "category": "Before prayer", "title": "Raise hands during Takbir", "description": "Raise hands up to shoulders or ears"},
        {"id": 2, "category": "During prayer", "title": "Place right hand over left", "description": "Place right hand over left hand on chest"},
        {"id": 3, "category": "During prayer", "title": "Recite a Surah after Al-Fatiha", "description": "Recite another Surah from the Quran after Al-Fatiha"},
        {"id": 4, "category": "During prayer", "title": "Say 'Ameen' after Al-Fatiha", "description": "Say 'Ameen' after reciting Al-Fatiha"},
        {"id": 5, "category": "During Ruku'", "title": "Repeat Tasbih 3 times", "description": "Say 'Subhana Rabbiyal Adhim' three times or more"},
        {"id": 6, "category": "During Sujood", "title": "Repeat Tasbih 3 times", "description": "Say 'Subhana Rabbiyal A'la' three times or more"},
        {"id": 7, "category": "After prayer", "title": "Recite Adhkar", "description": "Recite invocations after prayer"},
        {"id": 8, "category": "After prayer", "title": "Say 'Astaghfirullah' 3 times", "description": "Ask Allah for forgiveness three times"}
    ],
    "ar": [
        {"id": 1, "category": "قبل الصلاة", "title": "رفع اليدين عند التكبير", "description": "رفع اليدين إلى المنكبين أو الأذنين"},
        {"id": 2, "category": "أثناء الصلاة", "title": "وضع اليد اليمنى على اليسرى", "description": "وضع اليد اليمنى على اليد اليسرى على الصدر"},
        {"id": 3, "category": "أثناء الصلاة", "title": "قراءة سورة بعد الفاتحة", "description": "قراءة سورة أخرى من القرآن بعد الفاتحة"},
        {"id": 4, "category": "أثناء الصلاة", "title": "قول 'آمين' بعد الفاتحة", "description": "قول 'آمين' بعد قراءة الفاتحة"},
        {"id": 5, "category": "أثناء الركوع", "title": "تكرار التسبيح 3 مرات", "description": "قول 'سبحان ربي العظيم' ثلاث مرات أو أكثر"},
        {"id": 6, "category": "أثناء السجود", "title": "تكرار التسبيح 3 مرات", "description": "قول 'سبحان ربي الأعلى' ثلاث مرات أو أكثر"},
        {"id": 7, "category": "بعد الصلاة", "title": "قراءة الأذكار", "description": "قراءة الأذكار بعد الصلاة"},
        {"id": 8, "category": "بعد الصلاة", "title": "قول 'أستغفر الله' 3 مرات", "description": "الاستغفار من الله ثلاث مرات"}
    ]
}

WOUDOU_STEPS = {
    "fr": [
        {"id": 1, "step": "Intention (Niyyah)", "description": "Avoir l'intention dans le cœur de faire les ablutions", "dua": "Bismillah"},
        {"id": 2, "step": "Laver les mains", "description": "Laver les mains trois fois jusqu'aux poignets", "dua": "Bismillah"},
        {"id": 3, "step": "Se rincer la bouche", "description": "Se rincer la bouche trois fois", "dua": ""},
        {"id": 4, "step": "Se rincer le nez", "description": "Aspirer l'eau dans le nez et l'expulser trois fois", "dua": ""},
        {"id": 5, "step": "Laver le visage", "description": "Laver le visage trois fois du front au menton", "dua": ""},
        {"id": 6, "step": "Laver les avant-bras", "description": "Laver les bras jusqu'aux coudes, trois fois, en commençant par le droit", "dua": ""},
        {"id": 7, "step": "Essuyer la tête", "description": "Passer les mains mouillées sur la tête une fois", "dua": ""},
        {"id": 8, "step": "Essuyer les oreilles", "description": "Essuyer l'intérieur et l'extérieur des oreilles", "dua": ""},
        {"id": 9, "step": "Laver les pieds", "description": "Laver les pieds jusqu'aux chevilles trois fois, en commençant par le droit", "dua": "Dua après woudou"}
    ],
    "en": [
        {"id": 1, "step": "Intention (Niyyah)", "description": "Have the intention in your heart to perform ablution", "dua": "Bismillah"},
        {"id": 2, "step": "Wash hands", "description": "Wash hands three times up to the wrists", "dua": "Bismillah"},
        {"id": 3, "step": "Rinse mouth", "description": "Rinse the mouth three times", "dua": ""},
        {"id": 4, "step": "Rinse nose", "description": "Sniff water into the nose and blow it out three times", "dua": ""},
        {"id": 5, "step": "Wash face", "description": "Wash the face three times from forehead to chin", "dua": ""},
        {"id": 6, "step": "Wash forearms", "description": "Wash arms up to elbows three times, starting with the right", "dua": ""},
        {"id": 7, "step": "Wipe head", "description": "Pass wet hands over the head once", "dua": ""},
        {"id": 8, "step": "Wipe ears", "description": "Wipe inside and outside of ears", "dua": ""},
        {"id": 9, "step": "Wash feet", "description": "Wash feet up to ankles three times, starting with the right", "dua": "Dua after wudu"}
    ],
    "ar": [
        {"id": 1, "step": "النية", "description": "النية في القلب للوضوء", "dua": "بسم الله"},
        {"id": 2, "step": "غسل اليدين", "description": "غسل اليدين ثلاث مرات إلى الرسغين", "dua": "بسم الله"},
        {"id": 3, "step": "المضمضة", "description": "المضمضة ثلاث مرات", "dua": ""},
        {"id": 4, "step": "الاستنشاق", "description": "استنشاق الماء في الأنف والاستنثار ثلاث مرات", "dua": ""},
        {"id": 5, "step": "غسل الوجه", "description": "غسل الوجه ثلاث مرات من الجبهة إلى الذقن", "dua": ""},
        {"id": 6, "step": "غسل الذراعين", "description": "غسل الذراعين إلى المرفقين ثلاث مرات، بدءاً باليمين", "dua": ""},
        {"id": 7, "step": "مسح الرأس", "description": "مسح الرأس بالأيدي المبللة مرة واحدة", "dua": ""},
        {"id": 8, "step": "مسح الأذنين", "description": "مسح داخل وخارج الأذنين", "dua": ""},
        {"id": 9, "step": "غسل القدمين", "description": "غسل القدمين إلى الكعبين ثلاث مرات، بدءاً باليمين", "dua": "دعاء بعد الوضوء"}
    ]
}

QUIZ_QUESTIONS = {
    "fr": [
        {"id": 1, "question": "Combien de fois doit-on se prosterner dans une unité de prière (rakat)?", "options": ["1 fois", "2 fois", "3 fois", "4 fois"], "correct": "2 fois", "difficulty": "easy"},
        {"id": 2, "question": "Quelle sourate doit-on obligatoirement réciter dans chaque rakat?", "options": ["Al-Ikhlas", "Al-Fatiha", "Al-Nas", "Al-Falaq"], "correct": "Al-Fatiha", "difficulty": "easy"},
        {"id": 3, "question": "Comment commence-t-on la prière?", "options": ["Par le Taslim", "Par le Sujood", "Par le Takbir", "Par le Ruku'"], "correct": "Par le Takbir", "difficulty": "easy"},
        {"id": 4, "question": "Combien de fois lave-t-on les mains pendant le woudou'?", "options": ["1 fois", "2 fois", "3 fois", "4 fois"], "correct": "3 fois", "difficulty": "medium"},
        {"id": 5, "question": "Que dit-on pendant le Ruku'?", "options": ["Allahu Akbar", "Subhana Rabbiyal Adhim", "Subhana Rabbiyal A'la", "Sami Allahu liman hamidah"], "correct": "Subhana Rabbiyal Adhim", "difficulty": "medium"}
    ],
    "en": [
        {"id": 1, "question": "How many times should we prostrate in one unit of prayer (rakat)?", "options": ["1 time", "2 times", "3 times", "4 times"], "correct": "2 times", "difficulty": "easy"},
        {"id": 2, "question": "Which Surah must be recited in every rakat?", "options": ["Al-Ikhlas", "Al-Fatiha", "Al-Nas", "Al-Falaq"], "correct": "Al-Fatiha", "difficulty": "easy"},
        {"id": 3, "question": "How do we start the prayer?", "options": ["With Taslim", "With Sujood", "With Takbir", "With Ruku'"], "correct": "With Takbir", "difficulty": "easy"},
        {"id": 4, "question": "How many times do we wash our hands during wudu?", "options": ["1 time", "2 times", "3 times", "4 times"], "correct": "3 times", "difficulty": "medium"},
        {"id": 5, "question": "What do we say during Ruku'?", "options": ["Allahu Akbar", "Subhana Rabbiyal Adhim", "Subhana Rabbiyal A'la", "Sami Allahu liman hamidah"], "correct": "Subhana Rabbiyal Adhim", "difficulty": "medium"}
    ],
    "ar": [
        {"id": 1, "question": "كم مرة نسجد في الركعة الواحدة؟", "options": ["مرة واحدة", "مرتين", "ثلاث مرات", "أربع مرات"], "correct": "مرتين", "difficulty": "easy"},
        {"id": 2, "question": "ما السورة التي يجب قراءتها في كل ركعة؟", "options": ["الإخلاص", "الفاتحة", "الناس", "الفلق"], "correct": "الفاتحة", "difficulty": "easy"},
        {"id": 3, "question": "كيف نبدأ الصلاة؟", "options": ["بالتسليم", "بالسجود", "بالتكبير", "بالركوع"], "correct": "بالتكبير", "difficulty": "easy"},
        {"id": 4, "question": "كم مرة نغسل اليدين في الوضوء؟", "options": ["مرة واحدة", "مرتين", "ثلاث مرات", "أربع مرات"], "correct": "ثلاث مرات", "difficulty": "medium"},
        {"id": 5, "question": "ماذا نقول في الركوع؟", "options": ["الله أكبر", "سبحان ربي العظيم", "سبحان ربي الأعلى", "سمع الله لمن حمده"], "correct": "سبحان ربي العظيم", "difficulty": "medium"}
    ]
}


# API Routes
@api_router.get("/")
async def root():
    return {"message": "Islamic Education API"}


@api_router.get("/obligations/{lang}")
async def get_obligations(lang: str = "fr"):
    return {"obligations": OBLIGATIONS_DATA.get(lang, OBLIGATIONS_DATA["fr"])}


@api_router.get("/sunan/{lang}")
async def get_sunan(lang: str = "fr"):
    return {"sunan": SUNAN_DATA.get(lang, SUNAN_DATA["fr"])}


@api_router.get("/woudou/{lang}")
async def get_woudou(lang: str = "fr"):
    return {"steps": WOUDOU_STEPS.get(lang, WOUDOU_STEPS["fr"])}


@api_router.get("/quiz/{lang}")
async def get_quiz(lang: str = "fr"):
    return {"questions": QUIZ_QUESTIONS.get(lang, QUIZ_QUESTIONS["fr"])}


@api_router.post("/quiz/answer")
async def submit_quiz_answer(answer: QuizAnswer):
    # Store the answer in MongoDB
    doc = answer.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.quiz_answers.insert_one(doc)
    return {"success": True, "is_correct": answer.is_correct}


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

import { useState, useEffect } from 'react';
import '@/App.css';
import { BrowserRouter, Routes, Route, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from '@/components/ui/accordion';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { toast } from 'sonner';
import { Home as HomeIcon, Droplets, BookOpen, Star, Brain, Users, Award, Languages, Baby, User } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const translations = {
  fr: {
    appTitle: "Apprendre la Prière",
    appSubtitle: "Enseignement islamique pour tous",
    chooseProfile: "Choisir un profil",
    child: "Enfant",
    adult: "Adulte",
    selectLanguage: "Langue",
    home: "Accueil",
    woudou: "Ablution (Woudou')",
    obligations: "10 Obligations",
    sunan: "Les Sunan",
    quiz: "Quiz",
    start: "Commencer",
    next: "Suivant",
    previous: "Précédent",
    submit: "Soumettre",
    correct: "Correct!",
    incorrect: "Incorrect",
    score: "Score",
    stepsTitle: "Étapes du Woudou'",
    obligationsTitle: "Les 10 Obligations de la Prière",
    sunanTitle: "Les Sunan de la Prière",
    quizTitle: "Testez vos connaissances"
  },
  en: {
    appTitle: "Learn Prayer",
    appSubtitle: "Islamic education for all",
    chooseProfile: "Choose a profile",
    child: "Child",
    adult: "Adult",
    selectLanguage: "Language",
    home: "Home",
    woudou: "Ablution (Wudu)",
    obligations: "10 Obligations",
    sunan: "The Sunan",
    quiz: "Quiz",
    start: "Start",
    next: "Next",
    previous: "Previous",
    submit: "Submit",
    correct: "Correct!",
    incorrect: "Incorrect",
    score: "Score",
    stepsTitle: "Steps of Wudu",
    obligationsTitle: "The 10 Obligations of Prayer",
    sunanTitle: "The Sunan of Prayer",
    quizTitle: "Test your knowledge"
  },
  ar: {
    appTitle: "تعلم الصلاة",
    appSubtitle: "التعليم الإسلامي للجميع",
    chooseProfile: "اختر الملف الشخصي",
    child: "طفل",
    adult: "بالغ",
    selectLanguage: "اللغة",
    home: "الرئيسية",
    woudou: "الوضوء",
    obligations: "10 واجبات",
    sunan: "السنن",
    quiz: "اختبار",
    start: "ابدأ",
    next: "التالي",
    previous: "السابق",
    submit: "إرسال",
    correct: "صحيح!",
    incorrect: "خطأ",
    score: "النتيجة",
    stepsTitle: "خطوات الوضوء",
    obligationsTitle: "واجبات الصلاة العشر",
    sunanTitle: "سنن الصلاة",
    quizTitle: "اختبر معرفتك"
  }
};

const HomePage = ({ onSelectProfile, language, setLanguage, t }) => {
  const navigate = useNavigate();

  return (
    <div className="home-container">
      <div className="home-content">
        <div className="hero-section">
          <div className="mosque-pattern"></div>
          <h1 className="app-title" data-testid="app-title">{t.appTitle}</h1>
          <p className="app-subtitle" data-testid="app-subtitle">{t.appSubtitle}</p>
        </div>

        <div className="language-selector">
          <Languages className="lang-icon" />
          <Select value={language} onValueChange={setLanguage}>
            <SelectTrigger className="language-select" data-testid="language-select">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="fr">Français</SelectItem>
              <SelectItem value="en">English</SelectItem>
              <SelectItem value="ar">العربية</SelectItem>
            </SelectContent>
          </Select>
        </div>

        <div className="profile-section">
          <h2 className="section-title" data-testid="choose-profile-title">{t.chooseProfile}</h2>
          <div className="profile-cards">
            <Card 
              className="profile-card child-card" 
              onClick={() => onSelectProfile('child')}
              data-testid="child-profile-card"
            >
              <CardContent className="profile-card-content">
                <Baby className="profile-icon" />
                <h3>{t.child}</h3>
              </CardContent>
            </Card>
            <Card 
              className="profile-card adult-card" 
              onClick={() => onSelectProfile('adult')}
              data-testid="adult-profile-card"
            >
              <CardContent className="profile-card-content">
                <User className="profile-icon" />
                <h3>{t.adult}</h3>
              </CardContent>
            </Card>
          </div>
        </div>

        <div className="modules-grid">
          <Card className="module-card" onClick={() => navigate('/woudou')} data-testid="woudou-module-card">
            <CardHeader>
              <Droplets className="module-icon" />
              <CardTitle>{t.woudou}</CardTitle>
            </CardHeader>
          </Card>
          <Card className="module-card" onClick={() => navigate('/obligations')} data-testid="obligations-module-card">
            <CardHeader>
              <BookOpen className="module-icon" />
              <CardTitle>{t.obligations}</CardTitle>
            </CardHeader>
          </Card>
          <Card className="module-card" onClick={() => navigate('/sunan')} data-testid="sunan-module-card">
            <CardHeader>
              <Star className="module-icon" />
              <CardTitle>{t.sunan}</CardTitle>
            </CardHeader>
          </Card>
          <Card className="module-card" onClick={() => navigate('/quiz')} data-testid="quiz-module-card">
            <CardHeader>
              <Brain className="module-icon" />
              <CardTitle>{t.quiz}</CardTitle>
            </CardHeader>
          </Card>
        </div>
      </div>
    </div>
  );
};

const WoudouPage = ({ language, t }) => {
  const [steps, setSteps] = useState([]);
  const [currentStep, setCurrentStep] = useState(0);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchSteps = async () => {
      try {
        const response = await axios.get(`${API}/woudou/${language}`);
        setSteps(response.data.steps);
      } catch (error) {
        console.error('Error fetching woudou steps:', error);
        toast.error('Erreur de chargement');
      }
    };
    fetchSteps();
  }, [language]);

  return (
    <div className="page-container">
      <div className="page-header">
        <Button onClick={() => navigate('/')} variant="outline" data-testid="home-button">
          <HomeIcon className="mr-2" /> {t.home}
        </Button>
        <h1 className="page-title" data-testid="woudou-page-title">{t.stepsTitle}</h1>
      </div>

      <div className="woudou-content">
        {steps.length > 0 && (
          <Card className="woudou-card">
            <CardHeader>
              <div className="step-badge" data-testid="step-badge">
                <Badge variant="secondary">Étape {currentStep + 1}/{steps.length}</Badge>
              </div>
              <CardTitle className="step-title" data-testid="step-title">{steps[currentStep].step}</CardTitle>
              <CardDescription className="step-description" data-testid="step-description">{steps[currentStep].description}</CardDescription>
            </CardHeader>
            <CardContent>
              {steps[currentStep].dua && (
                <div className="dua-box" data-testid="dua-box">
                  <p className="dua-text">{steps[currentStep].dua}</p>
                </div>
              )}
              <Progress value={(currentStep + 1) / steps.length * 100} className="mt-4" />
            </CardContent>
          </Card>
        )}

        <div className="navigation-buttons">
          <Button 
            onClick={() => setCurrentStep(Math.max(0, currentStep - 1))} 
            disabled={currentStep === 0}
            data-testid="previous-button"
          >
            {t.previous}
          </Button>
          <Button 
            onClick={() => setCurrentStep(Math.min(steps.length - 1, currentStep + 1))} 
            disabled={currentStep === steps.length - 1}
            data-testid="next-button"
          >
            {t.next}
          </Button>
        </div>

        <div className="steps-timeline">
          {steps.map((step, index) => (
            <div 
              key={step.id} 
              className={`timeline-dot ${index <= currentStep ? 'active' : ''}`}
              onClick={() => setCurrentStep(index)}
              data-testid={`timeline-dot-${index}`}
            />
          ))}
        </div>
      </div>
    </div>
  );
};

const ObligationsPage = ({ language, t }) => {
  const [obligations, setObligations] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchObligations = async () => {
      try {
        const response = await axios.get(`${API}/obligations/${language}`);
        setObligations(response.data.obligations);
      } catch (error) {
        console.error('Error fetching obligations:', error);
        toast.error('Erreur de chargement');
      }
    };
    fetchObligations();
  }, [language]);

  return (
    <div className="page-container">
      <div className="page-header">
        <Button onClick={() => navigate('/')} variant="outline" data-testid="home-button">
          <HomeIcon className="mr-2" /> {t.home}
        </Button>
        <h1 className="page-title" data-testid="obligations-page-title">{t.obligationsTitle}</h1>
      </div>

      <div className="content-grid">
        {obligations.map((obligation, index) => (
          <Card key={obligation.id} className="obligation-card" data-testid={`obligation-card-${index}`}>
            <CardHeader>
              <div className="obligation-number">{obligation.id}</div>
              <CardTitle className="obligation-title">{obligation.title}</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="obligation-description">{obligation.description}</p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};

const SunanPage = ({ language, t }) => {
  const [sunan, setSunan] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchSunan = async () => {
      try {
        const response = await axios.get(`${API}/sunan/${language}`);
        setSunan(response.data.sunan);
      } catch (error) {
        console.error('Error fetching sunan:', error);
        toast.error('Erreur de chargement');
      }
    };
    fetchSunan();
  }, [language]);

  const groupedSunan = sunan.reduce((acc, sunnah) => {
    if (!acc[sunnah.category]) {
      acc[sunnah.category] = [];
    }
    acc[sunnah.category].push(sunnah);
    return acc;
  }, {});

  return (
    <div className="page-container">
      <div className="page-header">
        <Button onClick={() => navigate('/')} variant="outline" data-testid="home-button">
          <HomeIcon className="mr-2" /> {t.home}
        </Button>
        <h1 className="page-title" data-testid="sunan-page-title">{t.sunanTitle}</h1>
      </div>

      <div className="sunan-content">
        <Accordion type="single" collapsible className="sunan-accordion">
          {Object.entries(groupedSunan).map(([category, items], catIndex) => (
            <AccordionItem key={catIndex} value={`category-${catIndex}`} data-testid={`accordion-item-${catIndex}`}>
              <AccordionTrigger className="category-trigger" data-testid={`accordion-trigger-${catIndex}`}>
                <Star className="category-icon" />
                {category}
              </AccordionTrigger>
              <AccordionContent>
                <div className="sunan-list">
                  {items.map((sunnah, index) => (
                    <Card key={sunnah.id} className="sunnah-card" data-testid={`sunnah-card-${catIndex}-${index}`}>
                      <CardHeader>
                        <CardTitle className="sunnah-title">{sunnah.title}</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <p className="sunnah-description">{sunnah.description}</p>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>
      </div>
    </div>
  );
};

const QuizPage = ({ language, t }) => {
  const [questions, setQuestions] = useState([]);
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState('');
  const [score, setScore] = useState(0);
  const [showResult, setShowResult] = useState(false);
  const [answers, setAnswers] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchQuiz = async () => {
      try {
        const response = await axios.get(`${API}/quiz/${language}`);
        setQuestions(response.data.questions);
      } catch (error) {
        console.error('Error fetching quiz:', error);
        toast.error('Erreur de chargement');
      }
    };
    fetchQuiz();
  }, [language]);

  const handleAnswer = async () => {
    if (!selectedAnswer) return;

    const isCorrect = selectedAnswer === questions[currentQuestion].correct;
    if (isCorrect) {
      setScore(score + 1);
      toast.success(t.correct);
    } else {
      toast.error(t.incorrect);
    }

    const newAnswers = [...answers, { question: currentQuestion, answer: selectedAnswer, correct: isCorrect }];
    setAnswers(newAnswers);

    try {
      await axios.post(`${API}/quiz/answer`, {
        quiz_id: questions[currentQuestion].id,
        user_answer: selectedAnswer,
        is_correct: isCorrect
      });
    } catch (error) {
      console.error('Error submitting answer:', error);
    }

    if (currentQuestion < questions.length - 1) {
      setCurrentQuestion(currentQuestion + 1);
      setSelectedAnswer('');
    } else {
      setShowResult(true);
    }
  };

  const resetQuiz = () => {
    setCurrentQuestion(0);
    setSelectedAnswer('');
    setScore(0);
    setShowResult(false);
    setAnswers([]);
  };

  if (showResult) {
    return (
      <div className="page-container">
        <div className="page-header">
          <Button onClick={() => navigate('/')} variant="outline" data-testid="home-button">
            <HomeIcon className="mr-2" /> {t.home}
          </Button>
          <h1 className="page-title">{t.quizTitle}</h1>
        </div>

        <div className="quiz-result">
          <Card className="result-card">
            <CardHeader>
              <Award className="result-icon" />
              <CardTitle data-testid="quiz-result-title">{t.score}: {score}/{questions.length}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="stars-container">
                {[...Array(5)].map((_, i) => (
                  <Star 
                    key={i} 
                    className={`star ${i < (score / questions.length) * 5 ? 'filled' : ''}`}
                    data-testid={`star-${i}`}
                  />
                ))}
              </div>
              <Button onClick={resetQuiz} className="mt-4" data-testid="retry-button">{t.start}</Button>
            </CardContent>
          </Card>
        </div>
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <Button onClick={() => navigate('/')} variant="outline" data-testid="home-button">
          <HomeIcon className="mr-2" /> {t.home}
        </Button>
        <h1 className="page-title" data-testid="quiz-page-title">{t.quizTitle}</h1>
      </div>

      {questions.length > 0 && (
        <div className="quiz-content">
          <Card className="quiz-card">
            <CardHeader>
              <Badge variant="secondary" data-testid="question-badge">Question {currentQuestion + 1}/{questions.length}</Badge>
              <CardTitle className="question-title" data-testid="question-title">{questions[currentQuestion].question}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="options-grid">
                {questions[currentQuestion].options.map((option, index) => (
                  <Button
                    key={index}
                    variant={selectedAnswer === option ? "default" : "outline"}
                    className="option-button"
                    onClick={() => setSelectedAnswer(option)}
                    data-testid={`option-button-${index}`}
                  >
                    {option}
                  </Button>
                ))}
              </div>
              <Button 
                onClick={handleAnswer} 
                disabled={!selectedAnswer} 
                className="submit-button mt-4"
                data-testid="submit-answer-button"
              >
                {t.submit}
              </Button>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
};

function App() {
  const [language, setLanguage] = useState('fr');
  const [profile, setProfile] = useState(null);
  const t = translations[language];

  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={
            <HomePage 
              onSelectProfile={setProfile} 
              language={language} 
              setLanguage={setLanguage}
              t={t}
            />} 
          />
          <Route path="/woudou" element={<WoudouPage language={language} t={t} />} />
          <Route path="/obligations" element={<ObligationsPage language={language} t={t} />} />
          <Route path="/sunan" element={<SunanPage language={language} t={t} />} />
          <Route path="/quiz" element={<QuizPage language={language} t={t} />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;

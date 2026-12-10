import React, { useMemo, useState } from 'react';
import { Award, BookOpen, CheckCircle2, RotateCcw, Search, Sparkles, XCircle } from 'lucide-react';
import { EDUCATIONAL_QUIZ, GLOSSARY_ENTRIES, SUN_EARTH_PIPELINE } from '../data/education';

export const LearnSection: React.FC = () => {
  const [activeStep, setActiveStep] = useState<number>(1);
  const [glossarySearch, setGlossarySearch] = useState('');
  const [glossaryCategory, setGlossaryCategory] = useState<string>('All');

  // Quiz state
  const [currentQ, setCurrentQ] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState<Record<string, number>>({});
  const [quizCompleted, setQuizCompleted] = useState(false);

  const selectedPipeline =
    SUN_EARTH_PIPELINE.find((s) => s.step === activeStep) || SUN_EARTH_PIPELINE[0];

  const filteredGlossary = useMemo(() => {
    return GLOSSARY_ENTRIES.filter((item) => {
      if (glossaryCategory !== 'All' && item.category !== glossaryCategory) return false;
      if (!glossarySearch.trim()) return true;
      const q = glossarySearch.toLowerCase();
      return (
        item.term.toLowerCase().includes(q) ||
        item.scientificDefinition.toLowerCase().includes(q) ||
        item.simpleExplanation.toLowerCase().includes(q)
      );
    });
  }, [glossarySearch, glossaryCategory]);

  const question = EDUCATIONAL_QUIZ[currentQ];
  const chosenOption = selectedAnswers[question.id];
  const hasAnsweredCurrent = chosenOption !== undefined;
  const totalScore = EDUCATIONAL_QUIZ.reduce(
    (acc, q) => (selectedAnswers[q.id] === q.correctIndex ? acc + 1 : acc),
    0
  );

  const handleSelectAnswer = (index: number) => {
    if (hasAnsweredCurrent) return;
    setSelectedAnswers((prev) => ({ ...prev, [question.id]: index }));
  };

  const handleNextQuestion = () => {
    if (currentQ + 1 < EDUCATIONAL_QUIZ.length) {
      setCurrentQ((c) => c + 1);
    } else {
      setQuizCompleted(true);
    }
  };

  const handleResetQuiz = () => {
    setSelectedAnswers({});
    setCurrentQ(0);
    setQuizCompleted(false);
  };

  return (
    <div className="space-y-8">
      {/* Module F: Sun-Earth Science Learning Center */}
      <section className="rounded-2xl border border-slate-800 bg-space-900/90 p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-cyan-400">
              <Sparkles className="h-4 w-4" />
              Sun-Earth Science Learning Center
            </div>
            <h1 className="mt-1 text-xl font-bold text-white">
              How Solar Activity Interacts With Earth
            </h1>
            <p className="mt-1 text-sm text-slate-400">
              Explore the 6-stage journey from magnetic eruptions on the Sun to potential technological effects on Earth.
            </p>
          </div>
        </div>

        {/* Interactive SVG Sun-Earth Diagram */}
        <div className="mt-6 overflow-hidden rounded-2xl border border-slate-800 bg-space-950 p-4">
          <svg
            viewBox="0 0 920 230"
            className="h-auto w-full"
            role="img"
            aria-label="Interactive Sun to Earth space weather diagram"
          >
            <defs>
              <radialGradient id="sunGlow" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stopColor="#fde047" />
                <stop offset="55%" stopColor="#f97316" />
                <stop offset="100%" stopColor="#9a3412" stopOpacity="0" />
              </radialGradient>
              <linearGradient id="windStream" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#f59e0b" stopOpacity="0.65" />
                <stop offset="55%" stopColor="#22d3ee" stopOpacity="0.45" />
                <stop offset="100%" stopColor="#8b5cf6" stopOpacity="0.6" />
              </linearGradient>
            </defs>

            {/* Starfield dots */}
            <circle cx="240" cy="30" r="1.2" fill="#94a3b8" />
            <circle cx="420" cy="45" r="1.5" fill="#cbd5e1" />
            <circle cx="580" cy="25" r="1" fill="#94a3b8" />
            <circle cx="710" cy="52" r="1.3" fill="#cbd5e1" />
            <circle cx="330" cy="195" r="1.2" fill="#94a3b8" />
            <circle cx="630" cy="190" r="1.4" fill="#cbd5e1" />

            {/* Sun */}
            <circle cx="95" cy="115" r="78" fill="url(#sunGlow)" className="animate-pulse-slow" />
            <circle
              cx="95"
              cy="115"
              r="46"
              fill="#fb923c"
              stroke={activeStep === 1 ? '#fef08a' : '#fdba74'}
              strokeWidth={activeStep === 1 ? 3 : 1.5}
              className="cursor-pointer"
              onClick={() => setActiveStep(1)}
            />
            <text x="95" y="182" textAnchor="middle" fill="#fed7aa" fontSize="12" fontWeight="600">
              Sun
            </text>

            {/* Solar Flare burst */}
            <path
              d="M140 90 Q190 75 245 92"
              stroke={activeStep === 2 ? '#fde047' : '#fbbf24'}
              strokeWidth={activeStep === 2 ? 4 : 2}
              strokeDasharray="6 4"
              fill="none"
              className="cursor-pointer"
              onClick={() => setActiveStep(2)}
            />
            <text
              x="200"
              y="72"
              textAnchor="middle"
              fill={activeStep === 2 ? '#fef08a' : '#fcd34d'}
              fontSize="11"
              className="cursor-pointer"
              onClick={() => setActiveStep(2)}
            >
              X-Ray Flare (~8 min)
            </text>

            {/* CME Plasma Cloud */}
            <path
              d="M150 115 C240 65, 310 165, 390 115"
              stroke={activeStep === 3 ? '#38bdf8' : '#0ea5e9'}
              strokeWidth={activeStep === 3 ? 4 : 2.5}
              fill="none"
              className="cursor-pointer"
              onClick={() => setActiveStep(3)}
            />
            <ellipse
              cx="310"
              cy="115"
              rx="38"
              ry="24"
              fill="rgba(56, 189, 248, 0.16)"
              stroke={activeStep === 3 ? '#7dd3fc' : '#38bdf8'}
              strokeWidth={activeStep === 3 ? 2.5 : 1.5}
              className="cursor-pointer"
              onClick={() => setActiveStep(3)}
            />
            <text
              x="310"
              y="156"
              textAnchor="middle"
              fill={activeStep === 3 ? '#bae6fd' : '#7dd3fc'}
              fontSize="11"
              className="cursor-pointer"
              onClick={() => setActiveStep(3)}
            >
              CME Plasma (1–4 days)
            </text>

            {/* Solar Wind & L1 Monitor */}
            <line
              x1="355"
              y1="115"
              x2="655"
              y2="115"
              stroke="url(#windStream)"
              strokeWidth={activeStep === 4 ? 4 : 2.5}
              strokeDasharray="8 6"
              className="cursor-pointer"
              onClick={() => setActiveStep(4)}
            />
            <circle
              cx="530"
              cy="115"
              r="7"
              fill={activeStep === 4 ? '#22d3ee' : '#06b6d4'}
              className="cursor-pointer"
              onClick={() => setActiveStep(4)}
            />
            <text
              x="530"
              y="95"
              textAnchor="middle"
              fill={activeStep === 4 ? '#a5f3fc' : '#67e8f9'}
              fontSize="11"
              className="cursor-pointer"
              onClick={() => setActiveStep(4)}
            >
              L1 Spacecraft (DSCOVR)
            </text>

            {/* Earth Magnetosphere Bow Shock */}
            <path
              d="M685 52 C635 80, 635 150, 685 178"
              stroke={activeStep === 5 ? '#c4b5fd' : '#8b5cf6'}
              strokeWidth={activeStep === 5 ? 4 : 2.5}
              fill="none"
              className="cursor-pointer"
              onClick={() => setActiveStep(5)}
            />
            <path
              d="M720 62 C780 65, 830 88, 860 95 M720 168 C780 165, 830 142, 860 135"
              stroke="#6d28d9"
              strokeWidth="1.5"
              fill="none"
            />
            <text
              x="675"
              y="38"
              textAnchor="middle"
              fill={activeStep === 5 ? '#ddd6fe' : '#a78bfa'}
              fontSize="11"
              className="cursor-pointer"
              onClick={() => setActiveStep(5)}
            >
              Magnetosphere
            </text>

            {/* Earth & Tech */}
            <circle
              cx="735"
              cy="115"
              r="24"
              fill="#1d4ed8"
              stroke={activeStep === 6 ? '#67e8f9' : '#60a5fa'}
              strokeWidth={activeStep === 6 ? 3 : 1.5}
              className="cursor-pointer"
              onClick={() => setActiveStep(6)}
            />
            <circle cx="728" cy="108" r="8" fill="#10b981" opacity="0.7" />
            <text x="735" y="158" textAnchor="middle" fill="#bfdbfe" fontSize="11" fontWeight="600">
              Earth &amp; Tech
            </text>

            {/* Orbiting Satellite */}
            <rect
              x="795"
              y="98"
              width="14"
              height="10"
              rx="2"
              fill={activeStep === 6 ? '#22d3ee' : '#94a3b8'}
              className="cursor-pointer"
              onClick={() => setActiveStep(6)}
            />
            <text
              x="825"
              y="88"
              textAnchor="middle"
              fill={activeStep === 6 ? '#67e8f9' : '#cbd5e1'}
              fontSize="10"
              className="cursor-pointer"
              onClick={() => setActiveStep(6)}
            >
              Satellites / GPS / Grids
            </text>
          </svg>
        </div>

        {/* Step Pills */}
        <div className="mt-4 grid gap-2 sm:grid-cols-3 lg:grid-cols-6">
          {SUN_EARTH_PIPELINE.map((item) => (
            <button
              key={item.step}
              type="button"
              onClick={() => setActiveStep(item.step)}
              className={`rounded-xl border px-3 py-2.5 text-left text-xs font-medium transition ${
                activeStep === item.step
                  ? 'border-cyan-400/60 bg-cyan-500/15 text-cyan-200'
                  : 'border-slate-800 bg-space-950/70 text-slate-300 hover:border-slate-700'
              }`}
            >
              {item.shortLabel}
            </button>
          ))}
        </div>

        {/* Selected Step Detail */}
        <div className="mt-4 rounded-xl border border-slate-800 bg-space-950/70 p-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-base font-semibold text-white">{selectedPipeline.title}</h2>
            <span className="rounded-full border border-cyan-500/30 bg-cyan-500/10 px-2.5 py-0.5 font-mono text-xs text-cyan-300">
              {selectedPipeline.travelTime}
            </span>
          </div>
          <p className="mt-2 text-sm leading-relaxed text-slate-200">{selectedPipeline.summary}</p>
          <p className="mt-2 text-xs text-slate-400">
            <strong className="text-slate-300">Scientific Context:</strong>{' '}
            {selectedPipeline.scientificNote}
          </p>
        </div>
      </section>

      {/* Module G: Searchable Glossary */}
      <section className="rounded-2xl border border-slate-800 bg-space-900/90 p-6">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-violet-400">
              <BookOpen className="h-4 w-4" />
              Glossary &amp; Knowledge Center
            </div>
            <h2 className="mt-1 text-lg font-bold text-white">
              Key Space Weather Terms Explained
            </h2>
          </div>

          <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
            <select
              aria-label="Filter glossary category"
              value={glossaryCategory}
              onChange={(e) => setGlossaryCategory(e.target.value)}
              className="rounded-lg border border-slate-700 bg-space-950 px-3 py-2 text-xs text-slate-200 focus:border-cyan-500 focus:outline-none"
            >
              <option value="All">All Categories</option>
              <option value="Solar Activity">Solar Activity</option>
              <option value="Heliosphere">Heliosphere</option>
              <option value="Earth & Impacts">Earth &amp; Impacts</option>
              <option value="Scales & Metrics">Scales &amp; Metrics</option>
            </select>

            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-500" />
              <input
                type="text"
                value={glossarySearch}
                onChange={(e) => setGlossarySearch(e.target.value)}
                placeholder="Search glossary..."
                className="w-full rounded-lg border border-slate-700 bg-space-950 py-2 pl-8 pr-3 text-xs text-slate-100 placeholder:text-slate-500 focus:border-cyan-500 focus:outline-none sm:w-56"
              />
            </div>
          </div>
        </div>

        <div className="mt-5 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {filteredGlossary.map((entry) => (
            <article
              key={entry.term}
              className="flex flex-col justify-between rounded-xl border border-slate-800 bg-space-950/70 p-4"
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-sm font-bold text-white">{entry.term}</h3>
                  <span className="rounded-md bg-slate-800 px-2 py-0.5 text-[10px] text-cyan-300">
                    {entry.category}
                  </span>
                </div>
                <p className="mt-2.5 text-xs leading-relaxed text-slate-300">
                  <strong className="text-cyan-300">Simple:</strong> {entry.simpleExplanation}
                </p>
                <p className="mt-2 text-xs leading-relaxed text-slate-400">
                  <strong className="text-slate-300">Scientific:</strong>{' '}
                  {entry.scientificDefinition}
                </p>
              </div>
              <p className="mt-3 border-t border-slate-800/80 pt-2 text-[11px] text-violet-300/90">
                <strong>Why it matters:</strong> {entry.realWorldRelevance}
              </p>
            </article>
          ))}
        </div>
      </section>

      {/* Module H: Educational Quiz */}
      <section className="rounded-2xl border border-slate-800 bg-space-900/90 p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-400">
              <Award className="h-4 w-4" />
              Interactive Space Weather Quiz
            </div>
            <h2 className="mt-1 text-lg font-bold text-white">Test Your Understanding</h2>
          </div>
          <div className="text-xs font-mono text-slate-300">
            Score: {totalScore} / {EDUCATIONAL_QUIZ.length}
          </div>
        </div>

        {/* Progress Bar */}
        <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-space-950">
          <div
            className="h-full bg-gradient-to-r from-cyan-500 to-violet-500 transition-all duration-300"
            style={{
              width: `${
                ((quizCompleted ? EDUCATIONAL_QUIZ.length : currentQ + (hasAnsweredCurrent ? 1 : 0)) /
                  EDUCATIONAL_QUIZ.length) *
                100
              }%`,
            }}
          />
        </div>

        {quizCompleted ? (
          <div className="mt-6 rounded-xl border border-emerald-500/30 bg-emerald-950/20 p-6 text-center">
            <h3 className="text-lg font-bold text-white">
              Quiz Complete — {totalScore} out of {EDUCATIONAL_QUIZ.length} Correct!
            </h3>
            <p className="mt-2 text-sm text-slate-300">
              {totalScore >= 5
                ? 'Excellent grasp of solar-terrestrial physics and official NOAA space weather scales.'
                : 'Great effort! Review the Sun-Earth diagram and glossary above, then try again.'}
            </p>
            <button
              type="button"
              onClick={handleResetQuiz}
              className="mt-4 inline-flex items-center gap-2 rounded-lg border border-cyan-500/40 bg-cyan-500/15 px-4 py-2 text-xs font-semibold text-cyan-200 hover:bg-cyan-500/25"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Retake Quiz
            </button>
          </div>
        ) : (
          <div className="mt-6 space-y-4">
            <div className="text-xs font-medium text-slate-400">
              Question {currentQ + 1} of {EDUCATIONAL_QUIZ.length}
            </div>
            <h3 className="text-base font-semibold text-white">{question.question}</h3>

            <div className="grid gap-2.5">
              {question.options.map((option, idx) => {
                const isSelected = chosenOption === idx;
                const isCorrect = idx === question.correctIndex;
                let cls =
                  'border-slate-800 bg-space-950/80 text-slate-200 hover:border-cyan-500/40';
                if (hasAnsweredCurrent) {
                  if (isCorrect) {
                    cls = 'border-emerald-500/60 bg-emerald-950/30 text-emerald-200';
                  } else if (isSelected) {
                    cls = 'border-rose-500/60 bg-rose-950/30 text-rose-200';
                  } else {
                    cls = 'border-slate-800/60 bg-space-950/40 text-slate-500';
                  }
                }
                return (
                  <button
                    key={option}
                    type="button"
                    disabled={hasAnsweredCurrent}
                    onClick={() => handleSelectAnswer(idx)}
                    className={`flex items-center justify-between rounded-xl border px-4 py-3 text-left text-sm transition ${cls}`}
                  >
                    <span>{option}</span>
                    {hasAnsweredCurrent && isCorrect && (
                      <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
                    )}
                    {hasAnsweredCurrent && isSelected && !isCorrect && (
                      <XCircle className="h-4 w-4 shrink-0 text-rose-400" />
                    )}
                  </button>
                );
              })}
            </div>

            {hasAnsweredCurrent && (
              <div className="rounded-xl border border-slate-700 bg-space-950 p-4">
                <p className="text-xs leading-relaxed text-slate-200">
                  <strong className="text-cyan-300">Explanation:</strong> {question.explanation}
                </p>
                <button
                  type="button"
                  onClick={handleNextQuestion}
                  className="mt-3 rounded-lg bg-cyan-500/20 px-4 py-1.5 text-xs font-semibold text-cyan-200 ring-1 ring-cyan-500/40 hover:bg-cyan-500/30"
                >
                  {currentQ + 1 < EDUCATIONAL_QUIZ.length ? 'Next Question →' : 'See Final Score'}
                </button>
              </div>
            )}
          </div>
        )}
      </section>
    </div>
  );
};

export interface GlossaryEntry {
  term: string;
  category: 'Solar Activity' | 'Heliosphere' | 'Earth & Impacts' | 'Scales & Metrics';
  scientificDefinition: string;
  simpleExplanation: string;
  realWorldRelevance: string;
}

export interface QuizQuestion {
  id: string;
  question: string;
  options: string[];
  correctIndex: number;
  explanation: string;
}

export interface SunEarthStep {
  step: number;
  title: string;
  shortLabel: string;
  travelTime: string;
  summary: string;
  scientificNote: string;
}

export const SUN_EARTH_PIPELINE: SunEarthStep[] = [
  {
    step: 1,
    title: 'Solar Magnetic Activity',
    shortLabel: '1. Active Sun',
    travelTime: 'Origin (0 min)',
    summary:
      'Twisted magnetic field lines around sunspots store vast amounts of energy in the Sun’s atmosphere (corona).',
    scientificNote:
      'Solar activity rises and falls over an ~11-year solar cycle, driven by the solar magnetic dynamo.',
  },
  {
    step: 2,
    title: 'Solar Flares (Electromagnetic Radiation)',
    shortLabel: '2. Solar Flares',
    travelTime: '~8 minutes to Earth',
    summary:
      'Sudden magnetic reconnection releases intense bursts of X-rays and extreme ultraviolet light traveling at the speed of light.',
    scientificNote:
      'Strong M- and X-class flares ionize Earth’s sunlit D-region ionosphere, causing NOAA R-scale HF radio blackouts.',
  },
  {
    step: 3,
    title: 'Coronal Mass Ejections (CMEs)',
    shortLabel: '3. CME Plasma Cloud',
    travelTime: '1 to 4 days to Earth',
    summary:
      'Massive eruptions can hurl billions of tons of magnetized plasma into space at hundreds or thousands of kilometers per second.',
    scientificNote:
      'Only Earth-directed CMEs interact with our planet; their impact depends strongly on magnetic orientation (southward Bz).',
  },
  {
    step: 4,
    title: 'Solar Wind Stream',
    shortLabel: '4. Solar Wind',
    travelTime: 'Continuous (~2–5 days)',
    summary:
      'A continuous stream of charged particles (mostly protons and electrons) flows outward from the Sun, carrying the Interplanetary Magnetic Field.',
    scientificNote:
      'NASA/NOAA spacecraft at the L1 Lagrange point (~1.5 million km upstream) measure speed, density, and Bz 15–60 minutes before Earth arrival.',
  },
  {
    step: 5,
    title: 'Earth’s Magnetosphere Interaction',
    shortLabel: '5. Magnetosphere',
    travelTime: 'Real-time coupling',
    summary:
      'Earth’s magnetic shield deflects most solar particles, but strong southward magnetic fields can transfer energy into the magnetosphere.',
    scientificNote:
      'This energizes ring currents and polar electrojets, producing aurora and driving geomagnetic storms measured by the Kp index.',
  },
  {
    step: 6,
    title: 'Potential Technological Effects',
    shortLabel: '6. Earth Tech',
    travelTime: 'During active storms',
    summary:
      'Strong disturbances can affect HF radio, satellite navigation accuracy, spacecraft drag, polar flights, and high-latitude power grids.',
    scientificNote:
      'Actual effects vary with storm intensity (G/R/S scales), latitude, duration, and engineering protections.',
  },
];

export const GLOSSARY_ENTRIES: GlossaryEntry[] = [
  {
    term: 'Solar Flare',
    category: 'Solar Activity',
    scientificDefinition:
      'A sudden, localized release of magnetic energy in the solar atmosphere producing intense electromagnetic radiation across X-ray, UV, and radio wavelengths.',
    simpleExplanation:
      'A bright flash of high-energy light and X-rays from the Sun that reaches Earth in about 8 minutes.',
    realWorldRelevance:
      'Strong flares (M- and X-class) can temporarily disrupt high-frequency radio signals on the sunlit side of Earth (NOAA R-scale).',
  },
  {
    term: 'Coronal Mass Ejection',
    category: 'Solar Activity',
    scientificDefinition:
      'A large-scale expulsion of magnetized plasma from the solar corona into the heliosphere, traveling between ~250 and >2,500 km/s.',
    simpleExplanation:
      'A giant cloud of charged solar gas and magnetic field launched into space—much slower than light, taking 1 to 4 days if aimed at Earth.',
    realWorldRelevance:
      'Earth-directed CMEs with southward magnetic fields are the primary drivers of strong geomagnetic storms.',
  },
  {
    term: 'Solar Wind',
    category: 'Heliosphere',
    scientificDefinition:
      'A continuous supersonic outflow of ionized plasma (primarily protons and electrons) expanding outward from the solar corona into interplanetary space.',
    simpleExplanation:
      'A constant stream of charged particles blowing outward from the Sun past Earth every day.',
    realWorldRelevance:
      'Fast solar wind streams from coronal holes can keep geomagnetic activity unsettled and enhance high-latitude aurora.',
  },
  {
    term: 'Magnetosphere',
    category: 'Earth & Impacts',
    scientificDefinition:
      'The region of space surrounding Earth dominated by Earth’s internal geomagnetic field, which deflects and shapes incoming solar wind plasma.',
    simpleExplanation:
      'Earth’s invisible magnetic protective bubble that shields us from most incoming solar particles.',
    realWorldRelevance:
      'Protects Earth’s surface and satellites inside lower orbits, though compression during storms transfers energy into upper-atmosphere currents.',
  },
  {
    term: 'Geomagnetic Storm',
    category: 'Earth & Impacts',
    scientificDefinition:
      'A major temporary disturbance of Earth’s magnetosphere caused by efficient energy exchange from incoming solar wind structures (such as CMEs or HSS) into the magnetosphere-ionosphere system.',
    simpleExplanation:
      'A temporary shake-up of Earth’s magnetic field triggered when strong solar plasma clouds push against our magnetic shield.',
    realWorldRelevance:
      'Classified on the NOAA G1–G5 scale; stronger storms can trigger aurora, satellite drag, GNSS inaccuracies, and power-grid voltage management issues.',
  },
  {
    term: 'Kp Index',
    category: 'Scales & Metrics',
    scientificDefinition:
      'A quasi-logarithmic 0–9 planetary geomagnetic index derived every 3 hours from magnetometer stations worldwide measuring horizontal magnetic field fluctuations.',
    simpleExplanation:
      'A global 0-to-9 score showing how disturbed Earth’s magnetic field is right now. Five or higher means a geomagnetic storm is underway.',
    realWorldRelevance:
      'Directly maps to NOAA’s G-scale: Kp 5 = G1, Kp 6 = G2, Kp 7 = G3, Kp 8 = G4, Kp 9 = G5.',
  },
  {
    term: 'Interplanetary Magnetic Field',
    category: 'Heliosphere',
    scientificDefinition:
      'The Sun’s magnetic field carried outward through the solar system by the solar wind plasma; its north–south component (Bz) governs magnetospheric reconnection.',
    simpleExplanation:
      'The Sun’s magnetic field carried along inside the solar wind. When its north–south direction (Bz) points south, it links up easily with Earth’s field.',
    realWorldRelevance:
      'Strong negative (southward) Bz readings at L1 spacecraft often precede intensified geomagnetic storms and aurora.',
  },
  {
    term: 'Solar Radiation Storm',
    category: 'Scales & Metrics',
    scientificDefinition:
      'An enhancement of energetic solar protons (typically ≥10 MeV) accelerated near the Sun by major eruptions or CME-driven shock waves.',
    simpleExplanation:
      'A surge of fast-moving high-energy protons from the Sun that can reach Earth within tens of minutes to hours.',
    realWorldRelevance:
      'Classified on NOAA’s S1–S5 scale; mainly affects polar high-frequency radio, satellite electronics, and radiation monitoring on polar flights.',
  },
  {
    term: 'Radio Blackout',
    category: 'Scales & Metrics',
    scientificDefinition:
      'Ionospheric D-region absorption of high-frequency (3–30 MHz) radio waves caused by enhanced extreme-ultraviolet and X-ray ionization from solar flares.',
    simpleExplanation:
      'Temporary fading or loss of long-distance shortwave radio signals on the daylight side of Earth during a strong solar flare.',
    realWorldRelevance:
      'Classified on NOAA’s R1–R5 scale; affects aviation HF links, maritime emergency radio, and amateur shortwave operators.',
  },
];

export const EDUCATIONAL_QUIZ: QuizQuestion[] = [
  {
    id: 'q1',
    question:
      'How long does electromagnetic X-ray radiation from a solar flare take to reach Earth?',
    options: [
      'About 8 minutes (at the speed of light)',
      'About 2 to 4 days',
      'About 1 hour',
      'About 3 weeks',
    ],
    correctIndex: 0,
    explanation:
      'Solar flares emit X-rays and light traveling at the speed of light, reaching Earth in roughly 8 minutes. By contrast, CME plasma clouds take 1 to 4 days.',
  },
  {
    id: 'q2',
    question:
      'Which NOAA scale measures geomagnetic storm intensity derived from the planetary Kp index?',
    options: [
      'R-scale (Radio Blackouts)',
      'S-scale (Solar Radiation Storms)',
      'G-scale (Geomagnetic Storms)',
      'F-scale (Flare Index)',
    ],
    correctIndex: 2,
    explanation:
      'NOAA uses the G-scale (G1–G5) for geomagnetic storms (Kp 5 through 9), R-scale for radio blackouts, and S-scale for solar radiation storms.',
  },
  {
    id: 'q3',
    question:
      'Why does a solar flare radio blackout (R1–R5) NOT directly cause power grid blackouts?',
    options: [
      'Solar flares only affect the night side of Earth',
      'X-ray flares ionize the upper atmosphere for HF radio absorption, whereas grid currents are driven by geomagnetic field changes (G-scale)',
      'Power grids are shielded by the Moon',
      'HF radio uses higher voltage than power lines',
    ],
    correctIndex: 1,
    explanation:
      'Flare X-rays affect sunlit-side HF radio propagation via D-layer ionization. Geomagnetically induced currents in power lines require strong geomagnetic disturbances (G-scale storms).',
  },
  {
    id: 'q4',
    question:
      'Which Interplanetary Magnetic Field (IMF) orientation couples most strongly with Earth’s magnetosphere?',
    options: [
      'Strongly northward (+Bz)',
      'Zero magnetic field (Bt = 0)',
      'Sustained southward (−Bz)',
      'Purely east–west (+By)',
    ],
    correctIndex: 2,
    explanation:
      'Because Earth’s dayside magnetic field points northward, a southward (−Bz) IMF allows magnetic reconnection, transferring solar wind energy into the magnetosphere.',
  },
  {
    id: 'q5',
    question:
      'What does a Kp index of 7 correspond to on the official NOAA Geomagnetic Storm scale?',
    options: ['G1 (Minor)', 'G2 (Moderate)', 'G3 (Strong)', 'G5 (Extreme)'],
    correctIndex: 2,
    explanation:
      'Kp 5 = G1, Kp 6 = G2, Kp 7 = G3 (Strong), Kp 8 = G4 (Severe), and Kp 9 = G5 (Extreme).',
  },
  {
    id: 'q6',
    question:
      'If NASA DONKI reports a Coronal Mass Ejection (CME) leaving the Sun, what can we conclude immediately?',
    options: [
      'A G5 power outage is guaranteed within 24 hours',
      'Nothing until we track its trajectory, speed, and magnetic orientation upon arrival',
      'It immediately causes a daylight radio blackout',
      'All GPS satellites will stop working',
    ],
    correctIndex: 1,
    explanation:
      'A CME detection alone does not mean it is Earth-directed or will cause a severe storm. Trajectory modeling and upstream L1 measurements determine actual impact.',
  },
];

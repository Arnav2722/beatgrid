// import { Link } from 'react-router-dom';
// import { Zap, Music, Cpu, Download, ChevronRight, Activity, Radio, Layers } from 'lucide-react';

// const steps = [
//   { icon: <Music size={28} />, step: '01', title: 'Upload Three Tracks', desc: 'Drop any MP3 or WAV files. No special format needed.' },
//   { icon: <Cpu size={28} />, step: '02', title: 'AI Analyzes the Music', desc: 'BPM detection, key estimation, energy profiling and compatibility scoring run automatically.' },
//   { icon: <Download size={28} />, step: '03', title: 'Download Your Mashup', desc: 'Beat-synchronized crossfades produce a studio-quality DJ mix ready to play.' },
// ];

// const features = [
//   { icon: <Activity size={20} />, color: 'blue', title: 'BPM Detection', desc: 'Librosa beat tracking extracts precise tempo from every track.' },
//   { icon: <Radio size={20} />, color: 'violet', title: 'Key Analysis', desc: 'Krumhansl-Schmuckler chroma profiles estimate the musical key.' },
//   { icon: <Zap size={20} />, color: 'cyan', title: 'Smart Ordering', desc: 'All 6 permutations are scored and the optimal sequence is recommended.' },
//   { icon: <Layers size={20} />, color: 'blue', title: 'Beat Sync', desc: 'Up to ±8% tempo adjustment aligns beats across tracks seamlessly.' },
//   { icon: <Music size={20} />, color: 'violet', title: 'Crossfade Engine', desc: 'Equal-power crossfades blend tracks at musically appropriate moments.' },
//   { icon: <Download size={20} />, color: 'cyan', title: 'Download Ready', desc: 'Export the final mix as MP3 or WAV, instantly.' },
// ];

// const colorMap: Record<string, string> = {
//   blue: 'text-blue-400 bg-blue-500/10 border-blue-500/20',
//   violet: 'text-violet-400 bg-violet-500/10 border-violet-500/20',
//   cyan: 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20',
// };

// export default function Landing() {
//   return (
//     <div className="min-h-screen">
//       {/* Hero */}
//       <section className="relative overflow-hidden">
//         {/* Background gradient */}
//         <div className="absolute inset-0 bg-gradient-to-br from-blue-900/20 via-transparent to-violet-900/20 pointer-events-none" />
//         <div className="absolute top-20 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-blue-600/5 blur-3xl rounded-full pointer-events-none" />

//         <div className="relative max-w-5xl mx-auto px-6 pt-20 pb-28 text-center">
//           {/* Badge */}
//           <div className="inline-flex items-center gap-2 px-4 py-1.5 bg-blue-500/10 border border-blue-500/30 rounded-full text-blue-300 text-sm font-medium mb-8">
//             <Zap size={14} />
//             AI-Powered DJ Mixing Platform
//           </div>

//           {/* Headline */}
//           <h1 className="text-5xl md:text-7xl font-black tracking-tight mb-6">
//             Your Music.{' '}
//             <span className="gradient-text">Your Mix.</span>
//             <br />
//             Powered by AI.
//           </h1>

//           <p className="text-xl text-gray-400 max-w-2xl mx-auto mb-10 leading-relaxed">
//             Upload three tracks. Our AI analyzes BPM, key and energy, sequences
//             them optimally and blends them into a studio-quality mashup — no DJ
//             knowledge required.
//           </p>

//           {/* CTAs */}
//           <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
//             <Link
//               to="/studio"
//               className="flex items-center gap-2 px-8 py-4 bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-xl text-lg transition-all hover:scale-105 shadow-lg"
//             >
//               <Zap size={20} />
//               Start Mixing Free
//               <ChevronRight size={18} />
//             </Link>
//             <a
//               href="#how-it-works"
//               className="flex items-center gap-2 px-8 py-4 bg-white/5 hover:bg-white/10 text-gray-300 hover:text-white font-semibold rounded-xl text-lg border border-white/10 transition-all"
//             >
//               How It Works
//             </a>
//           </div>

//           {/* Stats */}
//           <div className="flex flex-wrap justify-center gap-10 mt-16 pt-10 border-t border-white/10">
//             {[
//               ['Real Audio Output', 'MP3 + WAV download'],
//               ['6 Permutations Scored', 'Best order recommended'],
//               ['3 Mixing Styles', 'Party, Smooth, Club'],
//             ].map(([title, sub]) => (
//               <div key={title} className="text-center">
//                 <div className="text-white font-bold text-lg">{title}</div>
//                 <div className="text-gray-500 text-sm mt-0.5">{sub}</div>
//               </div>
//             ))}
//           </div>
//         </div>
//       </section>

//       {/* How It Works */}
//       <section id="how-it-works" className="py-24 border-t border-[#2a2a3a]">
//         <div className="max-w-5xl mx-auto px-6">
//           <div className="text-center mb-14">
//             <h2 className="text-4xl font-bold mb-4">How It Works</h2>
//             <p className="text-gray-400 text-lg">Three steps. Real AI. Actual audio output.</p>
//           </div>

//           <div className="grid md:grid-cols-3 gap-6">
//             {steps.map((s, i) => (
//               <div key={i} className="relative bg-[#111118] border border-[#2a2a3a] rounded-2xl p-8 text-center">
//                 <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-gradient-to-r from-blue-600 to-violet-600 text-white text-xs font-bold px-3 py-1 rounded-full">
//                   {s.step}
//                 </div>
//                 <div className="w-14 h-14 mx-auto mb-5 bg-blue-500/10 border border-blue-500/20 rounded-xl flex items-center justify-center text-blue-400">
//                   {s.icon}
//                 </div>
//                 <h3 className="text-xl font-bold mb-3">{s.title}</h3>
//                 <p className="text-gray-400 leading-relaxed">{s.desc}</p>
//               </div>
//             ))}
//           </div>
//         </div>
//       </section>

//       {/* Features */}
//       <section className="py-24 border-t border-[#2a2a3a]">
//         <div className="max-w-5xl mx-auto px-6">
//           <div className="text-center mb-14">
//             <h2 className="text-4xl font-bold mb-4">What's Under the Hood</h2>
//             <p className="text-gray-400 text-lg">Real signal processing. Real AI. Real results.</p>
//           </div>

//           <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
//             {features.map((f, i) => (
//               <div key={i} className="bg-[#111118] border border-[#2a2a3a] rounded-xl p-6">
//                 <div className={`w-10 h-10 mb-4 border rounded-lg flex items-center justify-center ${colorMap[f.color]}`}>
//                   {f.icon}
//                 </div>
//                 <h3 className="font-bold text-white mb-2">{f.title}</h3>
//                 <p className="text-gray-400 text-sm leading-relaxed">{f.desc}</p>
//               </div>
//             ))}
//           </div>
//         </div>
//       </section>

//       {/* CTA Banner */}
//       <section className="py-20 border-t border-[#2a2a3a]">
//         <div className="max-w-3xl mx-auto px-6 text-center">
//           <div className="bg-gradient-to-r from-blue-600/20 to-violet-600/20 border border-blue-500/20 rounded-2xl p-10">
//             <h2 className="text-4xl font-bold mb-4">Ready to Mix?</h2>
//             <p className="text-gray-300 text-lg mb-8">
//               Upload three tracks and let the AI create something new.
//             </p>
//             <Link
//               to="/studio"
//               className="inline-flex items-center gap-2 px-8 py-4 bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-xl text-lg transition-all hover:scale-105"
//             >
//               <Zap size={20} />
//               Open DJ Studio
//             </Link>
//           </div>
//         </div>
//       </section>

//       {/* Footer */}
//       <footer className="border-t border-[#2a2a3a] py-8">
//         <div className="max-w-5xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4">
//           <div className="flex items-center gap-2">
//             <div className="w-6 h-6 rounded bg-gradient-to-br from-blue-600 to-violet-600 flex items-center justify-center">
//               <Music size={12} className="text-white" />
//             </div>
//             <span className="font-bold text-white text-sm">NEURALMIX AI</span>
//           </div>
//           <p className="text-gray-500 text-sm">
//             Built with Librosa · FastAPI · React · Pydub
//           </p>
//           <p className="text-gray-600 text-xs">
//             Hackathon Demo — 48h Sprint
//           </p>
//         </div>
//       </footer>
//     </div>
//   );
// }

import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  Disc3,
  Sliders,
  Cpu,
  Download,
  Activity,
  Radio,
  Layers,
} from "lucide-react";

const WORKFLOW = [
  {
    num: "01",
    icon: <Disc3 size={22} />,
    title: "Load 2 to N Audio Decks",
    desc: "Drop MP3 or WAV files across as many decks as your set requires. Instant local preview with zero format hassle.",
  },
  {
    num: "02",
    icon: <Cpu size={22} />,
    title: "Harmonic & Beat Profiling",
    desc: "Librosa DSP extracts exact BPM, beat grids, musical keys, and energy curves to compute the optimal track sequence.",
  },
  {
    num: "03",
    icon: <Download size={22} />,
    title: "Beat-Locked Master Export",
    desc: "3-band EQ bass swaps, high-pass filter sweeps, and mastered dynamics exported directly to 320kbps MP3 or WAV.",
  },
];

const ENGINE_SPECS = [
  {
    icon: <Activity size={18} />,
    code: "DSP // 01",
    title: "Sample-Accurate Beat Grids",
    desc: "Every transition snaps strictly onto downbeat boundaries so kick drums never clash.",
  },
  {
    icon: <Sliders size={18} />,
    code: "DSP // 02",
    title: "3-Band EQ Bass Swap",
    desc: "Low-end frequencies swap cleanly at the midpoint downbeat while highs glide through a progressive filter.",
  },
  {
    icon: <Radio size={18} />,
    code: "DSP // 03",
    title: "Circle-of-Fifths Sequencing",
    desc: "Evaluates harmonic key distance, tempo proximity, and energy flow to rank the cleanest track order.",
  },
  {
    icon: <Layers size={18} />,
    code: "DSP // 04",
    title: "Transition-Only Tempo Lock",
    desc: "Tracks stay at 100% natural speed throughout their body; tempo sync engages strictly inside the overlap window.",
  },
];

export default function Landing() {
  return (
    <div className="min-h-screen bg-[#09090b] text-[#fafafa] studio-grid-bg">
      {/* Hero Section — Full-bleed edge-to-edge architectural layout */}
      <section className="w-full border-b border-zinc-800/90">
        <div className="w-full px-6 sm:px-10 lg:px-16 pt-16 pb-20 lg:pt-24 lg:pb-28">
          {/* Top Metadata Strip */}
          <div className="flex flex-wrap items-center justify-between gap-4 pb-10 mb-12 border-b border-zinc-800/80 text-xs font-mono uppercase tracking-[0.2em] text-zinc-400">
            <div className="flex items-center gap-3">
              <span className="inline-block w-2 h-2 rounded-full bg-white" />
              <span>NEURALMIX // AUDIO ENGINE V2.0</span>
            </div>
            <div className="flex items-center gap-6 text-zinc-500">
              <span>44.1 KHZ STEREO</span>
              <span className="hidden sm:inline">MULTI-DECK ARCHITECTURE</span>
            </div>
          </div>

          {/* Main Asymmetric Headline Grid */}
          <div className="grid lg:grid-cols-12 gap-10 lg:gap-12 items-end">
            <div className="lg:col-span-8">
              <h1 className="text-5xl sm:text-7xl lg:text-[5.5rem] font-bold tracking-tight leading-[0.98] text-white">
                Precision AI
                <br />
                <span className="mono-gradient-text">DJ Mixing.</span>
              </h1>
            </div>

            <div className="lg:col-span-4 flex flex-col justify-between space-y-8">
              <p className="text-base sm:text-lg text-zinc-400 leading-relaxed">
                Load two, three, or more tracks. Our DSP engine analyzes tempo,
                key, and energy to craft beat-locked DJ transitions with studio
                mastering.
              </p>

              <div className="flex flex-wrap items-center gap-4">
                <Link
                  to="/studio"
                  className="inline-flex items-center justify-center gap-2.5 px-7 py-4 bg-white text-black hover:bg-zinc-200 font-semibold text-base rounded-lg transition-all"
                >
                  Open Studio
                  <ArrowUpRight size={18} />
                </Link>
                <a
                  href="#architecture"
                  className="inline-flex items-center justify-center px-6 py-4 bg-zinc-900/90 hover:bg-zinc-800 text-zinc-200 border border-zinc-800 font-medium text-base rounded-lg transition-colors"
                >
                  How It Works
                </a>
              </div>
            </div>
          </div>

          {/* Bottom Telemetry Bar */}
          <div className="grid grid-cols-2 lg:grid-cols-4 border-t border-zinc-800/90 mt-16 pt-8 gap-8">
            {[
              { label: "DECK CAPACITY", value: "2 to N Tracks" },
              { label: "TRANSITION DSP", value: "3-Band EQ + Filter" },
              { label: "TEMPO INTEGRITY", value: "100% Native Body" },
              { label: "MASTER EXPORT", value: "MP3 320k / WAV" },
            ].map((stat) => (
              <div key={stat.label}>
                <div className="text-[11px] font-mono uppercase tracking-[0.2em] text-zinc-500 mb-1.5">
                  {stat.label}
                </div>
                <div className="text-lg sm:text-xl font-semibold text-zinc-100">
                  {stat.value}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Workflow Section — Flush Hairline Grid */}
      <section
        id="architecture"
        className="w-full border-b border-zinc-800/90 bg-[#0c0c0e]"
      >
        <div className="w-full px-6 sm:px-10 lg:px-16 py-20 lg:py-24">
          <div className="flex flex-col md:flex-row md:items-end justify-between mb-14 gap-4">
            <div>
              <p className="text-xs font-mono uppercase tracking-[0.2em] text-zinc-500 mb-3">
                SIGNAL FLOW
              </p>
              <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white">
                Three-Stage Studio Pipeline
              </h2>
            </div>
            <p className="text-zinc-400 text-base max-w-md">
              From raw stems or full tracks to a cohesive, loudness-normalized
              mix in minutes.
            </p>
          </div>

          <div className="grid md:grid-cols-3 border border-zinc-800 divide-y md:divide-y-0 md:divide-x divide-zinc-800 bg-[#09090b]">
            {WORKFLOW.map((item) => (
              <div
                key={item.num}
                className="p-8 lg:p-10 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-8">
                    <span className="font-mono text-xs tracking-widest text-zinc-500 px-2.5 py-1 border border-zinc-800 rounded">
                      STEP {item.num}
                    </span>
                    <span className="text-zinc-300">{item.icon}</span>
                  </div>
                  <h3 className="text-xl sm:text-2xl font-bold text-white mb-3">
                    {item.title}
                  </h3>
                  <p className="text-zinc-400 text-base leading-relaxed">
                    {item.desc}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* DSP Capabilities — Full-width Technical Grid */}
      <section className="w-full border-b border-zinc-800/90">
        <div className="w-full px-6 sm:px-10 lg:px-16 py-20 lg:py-24">
          <div className="mb-14">
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-zinc-500 mb-3">
              AUDIO ENGINEERING
            </p>
            <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white">
              Built Like a Hardware Console
            </h2>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 border border-zinc-800 divide-y sm:divide-y-0 sm:divide-x divide-zinc-800 bg-[#0c0c0e]">
            {ENGINE_SPECS.map((spec) => (
              <div key={spec.code} className="p-7 lg:p-8">
                <div className="flex items-center justify-between text-zinc-500 mb-6">
                  <span className="text-xs font-mono tracking-widest">
                    {spec.code}
                  </span>
                  <span className="text-zinc-300">{spec.icon}</span>
                </div>
                <h3 className="text-lg font-bold text-white mb-2.5">
                  {spec.title}
                </h3>
                <p className="text-sm text-zinc-400 leading-relaxed">
                  {spec.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Minimalist Bottom CTA */}
      <section className="w-full">
        <div className="w-full px-6 sm:px-10 lg:px-16 py-20 lg:py-24 flex flex-col lg:flex-row items-start lg:items-center justify-between gap-8">
          <div>
            <h2 className="text-3xl sm:text-5xl font-bold text-white mb-3">
              Ready to build your set?
            </h2>
            <p className="text-zinc-400 text-lg">
              Load your tracks into the decks and generate a seamless mashup
              now.
            </p>
          </div>
          <Link
            to="/studio"
            className="inline-flex items-center gap-3 px-8 py-4 bg-white text-black hover:bg-zinc-200 font-semibold text-base rounded-lg transition-all shrink-0"
          >
            Launch DJ Studio
            <ArrowUpRight size={18} />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="w-full border-t border-zinc-800/90 px-6 sm:px-10 lg:px-16 py-8">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 text-xs font-mono text-zinc-500">
          <span className="text-zinc-300 font-semibold tracking-widest">
            NEURALMIX STUDIO
          </span>
          <span>LIBROSA · SCIPY · PYDUB · FASTAPI · REACT</span>
        </div>
      </footer>
    </div>
  );
}
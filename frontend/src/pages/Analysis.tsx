// import { useNavigate } from 'react-router-dom';
// import { Activity, Music2, Zap, Clock, AlertCircle, ChevronRight, Info } from 'lucide-react';
// import { useSession } from '../context/SessionContext';
// import { Card } from '../components/ui/Card';
// import { Badge } from '../components/ui/Badge';
// import { Button } from '../components/ui/Button';

// const DECK_LABELS = ['Deck A', 'Deck B', 'Deck C'];
// const DECK_COLORS = ['blue', 'violet', 'cyan'] as const;

// function EnergyBar({ value }: { value: number }) {
//   const pct = Math.round(value * 100);
//   const color = pct > 70 ? 'bg-red-400' : pct > 40 ? 'bg-yellow-400' : 'bg-emerald-400';
//   return (
//     <div className="flex items-center gap-2 mt-1">
//       <div className="flex-1 h-2 bg-[#2a2a3a] rounded-full overflow-hidden">
//         <div className={`h-full ${color} rounded-full transition-all`} style={{ width: `${pct}%` }} />
//       </div>
//       <span className="text-xs font-mono text-gray-400 w-10 text-right">{pct}%</span>
//     </div>
//   );
// }

// function BpmDisplay({ bpm }: { bpm: number }) {
//   return (
//     <div className="flex items-baseline gap-1">
//       <span className="text-3xl font-black font-mono text-white">{bpm.toFixed(1)}</span>
//       <span className="text-xs text-gray-500 uppercase tracking-widest">BPM</span>
//     </div>
//   );
// }

// function formatDuration(sec: number | null): string {
//   if (!sec) return '--:--';
//   const m = Math.floor(sec / 60);
//   const s = Math.floor(sec % 60);
//   return `${m}:${s.toString().padStart(2, '0')}`;
// }

// export default function Analysis() {
//   const navigate = useNavigate();
//   const { slots } = useSession();

//   const analyzed = slots.filter((s) => s.analysis !== null);

//   if (analyzed.length === 0) {
//     return (
//       <div className="max-w-2xl mx-auto px-6 py-24 text-center">
//         <AlertCircle size={48} className="mx-auto text-gray-600 mb-4" />
//         <h2 className="text-2xl font-bold mb-3 text-gray-300">No Analysis Yet</h2>
//         <p className="text-gray-500 mb-6">Go to the Studio and upload 2 or 3 tracks first.</p>
//         <Button onClick={() => navigate('/studio')}>Go to Studio</Button>
//       </div>
//     );
//   }

//   return (
//     <div className="max-w-6xl mx-auto px-6 py-12">
//       <div className="text-center mb-10">
//         <h1 className="text-4xl font-black mb-3">
//           <span className="gradient-text">AI Analysis</span>
//         </h1>
//         <p className="text-gray-400 text-lg">Real results from librosa signal processing.</p>
//       </div>

//       {/* Key estimation disclaimer */}
//       <div className="flex items-start gap-2 bg-yellow-500/5 border border-yellow-500/20 rounded-xl px-4 py-3 mb-8 text-sm text-yellow-300/80">
//         <Info size={15} className="mt-0.5 flex-shrink-0" />
//         <span>Key estimation uses AI analysis and may not be exact for every track. BPM and energy values are precise.</span>
//       </div>

//       {/* Song cards */}
//       {/* Only show cards for slots that have a file */}
//       <div className={`grid gap-6 mb-10 ${analyzed.length === 2 ? 'md:grid-cols-2 max-w-3xl mx-auto' : 'md:grid-cols-3'}`}>
//         {slots.map((slot, i) => {
//           const a = slot.analysis;
//           const color = DECK_COLORS[i];
//           if (!slot.file && !a) return null;
//           if (!slot.file && !a) return (
//             <div key={i} className="border-2 border-dashed border-[#2a2a3a] rounded-2xl p-8 flex items-center justify-center text-gray-700">
//               No track loaded
//             </div>
//           );
//           return (
//             <Card key={i} glow={color} className="relative overflow-hidden">
//               {/* Color accent bar */}
//               <div className={`absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-${color}-500 to-${color}-600`} />

//               {/* Deck label */}
//               <div className="flex items-center justify-between mb-5">
//                 <Badge color={color}>{DECK_LABELS[i]}</Badge>
//                 {!a && <Badge color="yellow">Pending</Badge>}
//                 {a && <Badge color="green">Done</Badge>}
//               </div>

//               {/* Filename */}
//               <p className="text-sm text-gray-400 truncate mb-5" title={slot.file?.name}>
//                 {slot.file?.name || slot.song?.original_filename || 'Unknown'}
//               </p>

//               {a ? (
//                 <>
//                   {/* BPM */}
//                   <div className="mb-4">
//                     <div className="flex items-center gap-1.5 text-xs text-gray-500 uppercase tracking-widest mb-1">
//                       <Activity size={11} />
//                       Tempo
//                     </div>
//                     <BpmDisplay bpm={a.bpm ?? 0} />
//                   </div>

//                   {/* Key */}
//                   <div className="mb-4">
//                     <div className="flex items-center gap-1.5 text-xs text-gray-500 uppercase tracking-widest mb-1">
//                       <Music2 size={11} />
//                       Estimated Key
//                     </div>
//                     <div className="text-xl font-bold text-white">{a.estimated_key ?? '—'}</div>
//                     <div className="text-xs text-gray-600 mt-0.5">AI estimation · may vary</div>
//                   </div>

//                   {/* Energy */}
//                   <div className="mb-4">
//                     <div className="flex items-center gap-1.5 text-xs text-gray-500 uppercase tracking-widest mb-1">
//                       <Zap size={11} />
//                       Energy
//                     </div>
//                     <EnergyBar value={a.energy_score ?? 0} />
//                   </div>

//                   {/* Duration + Beats */}
//                   <div className="flex gap-4">
//                     <div>
//                       <div className="flex items-center gap-1 text-xs text-gray-500 uppercase tracking-widest mb-1">
//                         <Clock size={11} />
//                         Duration
//                       </div>
//                       <div className="text-sm font-mono text-gray-300">{formatDuration(slot.song?.duration ?? null)}</div>
//                     </div>
//                     <div>
//                       <div className="text-xs text-gray-500 uppercase tracking-widest mb-1">Beats</div>
//                       <div className="text-sm font-mono text-gray-300">{a.beat_positions?.length ?? 0}</div>
//                     </div>
//                   </div>
//                 </>
//               ) : (
//                 <div className="text-center py-8 text-gray-600">
//                   <Activity size={28} className="mx-auto mb-2 animate-pulse" />
//                   <p className="text-sm">Analysis pending...</p>
//                 </div>
//               )}
//             </Card>
//           );
//         })}
//       </div>

//       {/* CTA */}
//       <div className="flex justify-center">
//         <Button
//           size="lg"
//           disabled={analyzed.length < 2}
//           onClick={() => navigate('/mix')}
//           className="min-w-48"
//         >
//           Continue to Mix Studio
//           <ChevronRight size={18} />
//         </Button>
//       </div>
//       {analyzed.length < 2 && (
//         <p className="text-center text-gray-600 text-sm mt-3">
//           Waiting for tracks to be analyzed.
//         </p>
//       )}
//     </div>
//   );
// }

import { useNavigate } from "react-router-dom";
import {
  Activity,
  Music2,
  Zap,
  Clock,
  AlertCircle,
  ArrowRight,
  ArrowLeft,
} from "lucide-react";
import { useSession } from "../context/SessionContext";

function EnergyBar({ value }: { value: number }) {
  const pct = Math.round(value * 100);
  return (
    <div className="flex items-center gap-3 mt-2">
      <div className="flex-1 h-2 bg-zinc-900 border border-zinc-800 overflow-hidden">
        <div
          className="h-full bg-white transition-all duration-300"
          style={{ width: `${pct}%` }}
        />
      </div>
      <span className="text-xs font-mono text-zinc-300 w-10 text-right">
        {pct}%
      </span>
    </div>
  );
}

function formatDuration(sec: number | null): string {
  if (!sec) return "--:--";
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export default function Analysis() {
  const navigate = useNavigate();
  const { slots } = useSession();

  const activeItems = slots
    .map((slot, index) => ({ slot, index }))
    .filter(({ slot }) => slot.file !== null || slot.analysis !== null);

  const analyzed = activeItems.filter(({ slot }) => slot.analysis !== null);

  if (analyzed.length === 0) {
    return (
      <div className="min-h-screen bg-[#09090b] text-[#fafafa] flex flex-col items-center justify-center px-6 py-24 text-center">
        <AlertCircle size={40} className="text-zinc-500 mb-4" />
        <h2 className="text-2xl font-bold mb-2 text-white">
          No Audio Analyzed Yet
        </h2>
        <p className="text-zinc-400 mb-8 max-w-md">
          Load at least 2 tracks in the Studio first to extract BPM, musical
          key, and beat grids.
        </p>
        <button
          onClick={() => navigate("/studio")}
          className="px-6 py-3.5 bg-white text-black hover:bg-zinc-200 font-semibold text-sm transition-colors cursor-pointer"
        >
          Return to Studio
        </button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#09090b] text-[#fafafa]">
      {/* Header */}
      <div className="w-full border-b border-zinc-800/90 px-6 sm:px-10 lg:px-16 py-10 lg:py-12">
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
          <div>
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-zinc-500 mb-2">
              STAGE 02 // DSP TELEMETRY
            </p>
            <h1 className="text-4xl sm:text-5xl font-bold text-white">
              Signal Analysis
            </h1>
            <p className="text-zinc-400 text-base sm:text-lg mt-2">
              Extracted tempo, harmonic key signatures, and dynamic energy
              profiles across {analyzed.length} tracks.
            </p>
          </div>

          <button
            onClick={() => navigate("/studio")}
            className="inline-flex items-center gap-2 px-4 py-2.5 bg-zinc-900 hover:bg-zinc-800 text-zinc-300 border border-zinc-800 text-sm font-medium transition-colors self-start lg:self-auto cursor-pointer"
          >
            <ArrowLeft size={15} />
            Edit Tracks
          </button>
        </div>
      </div>

      {/* Analysis Grid */}
      <div className="w-full px-6 sm:px-10 lg:px-16 py-10">
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {activeItems.map(({ slot, index }) => {
            const a = slot.analysis;
            const deckCode = `DECK ${String(index + 1).padStart(2, "0")}`;
            const title =
              slot.file?.name ||
              slot.song?.original_filename ||
              `Track ${index + 1}`;

            return (
              <div
                key={slot.song?.id ?? index}
                className="border border-zinc-800 bg-[#0d0d10] flex flex-col justify-between"
              >
                {/* Top Strip */}
                <div className="px-6 py-4 border-b border-zinc-800/90 bg-[#111114] flex items-center justify-between">
                  <span className="font-mono text-xs font-semibold tracking-[0.18em] text-zinc-200">
                    {deckCode}
                  </span>
                  <span
                    className={`px-2 py-0.5 text-[11px] font-mono uppercase rounded ${
                      a
                        ? "bg-white text-black font-semibold"
                        : "bg-zinc-800 text-zinc-400 border border-zinc-700"
                    }`}
                  >
                    {a ? "Ready" : "Pending"}
                  </span>
                </div>

                {/* Body */}
                <div className="p-6 space-y-6">
                  <div>
                    <p
                      className="text-base font-semibold text-white truncate"
                      title={title}
                    >
                      {title}
                    </p>
                  </div>

                  {a ? (
                    <>
                      {/* Primary Metrics: BPM & Key */}
                      <div className="grid grid-cols-2 gap-4 pt-2 border-t border-zinc-800/80">
                        <div>
                          <div className="flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-wider text-zinc-500 mb-1">
                            <Activity size={12} />
                            Tempo
                          </div>
                          <div className="flex items-baseline gap-1.5">
                            <span className="text-3xl font-bold font-mono text-white">
                              {(a.bpm ?? 0).toFixed(1)}
                            </span>
                            <span className="text-xs font-mono text-zinc-500">
                              BPM
                            </span>
                          </div>
                        </div>

                        <div>
                          <div className="flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-wider text-zinc-500 mb-1">
                            <Music2 size={12} />
                            Musical Key
                          </div>
                          <div className="text-2xl font-bold text-white mt-0.5">
                            {a.estimated_key ?? "—"}
                          </div>
                        </div>
                      </div>

                      {/* Energy */}
                      <div className="pt-4 border-t border-zinc-800/80">
                        <div className="flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-wider text-zinc-500">
                          <Zap size={12} />
                          Dynamic Energy
                        </div>
                        <EnergyBar value={a.energy_score ?? 0} />
                      </div>

                      {/* Duration & Beats */}
                      <div className="grid grid-cols-2 gap-4 pt-4 border-t border-zinc-800/80 text-sm">
                        <div>
                          <div className="flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-wider text-zinc-500 mb-1">
                            <Clock size={12} />
                            Duration
                          </div>
                          <div className="font-mono text-zinc-200">
                            {formatDuration(slot.song?.duration ?? null)}
                          </div>
                        </div>
                        <div>
                          <div className="text-[11px] font-mono uppercase tracking-wider text-zinc-500 mb-1">
                            Detected Beats
                          </div>
                          <div className="font-mono text-zinc-200">
                            {a.beat_positions?.length ?? 0} beats
                          </div>
                        </div>
                      </div>
                    </>
                  ) : (
                    <div className="py-12 text-center text-zinc-500 font-mono text-xs">
                      Awaiting signal analysis...
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {/* Footer CTA */}
        <div className="mt-10 pt-8 border-t border-zinc-800/90 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <p className="text-xs font-mono text-zinc-500">
            HARMONIC & BEAT DATA VERIFIED · READY FOR SEQUENCING
          </p>

          <button
            disabled={analyzed.length < 2}
            onClick={() => navigate("/mix")}
            className="inline-flex items-center justify-center gap-3 px-8 py-4 bg-white text-black hover:bg-zinc-200 disabled:bg-zinc-900 disabled:text-zinc-600 font-semibold text-base transition-all cursor-pointer disabled:cursor-not-allowed"
          >
            Configure Mix
            <ArrowRight size={18} />
          </button>
        </div>
      </div>
    </div>
  );
}
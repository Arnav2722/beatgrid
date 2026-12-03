// import { useState, useEffect } from 'react';
// import { useNavigate } from 'react-router-dom';
// import { Shuffle, Sparkles, AlertCircle, Loader2, ArrowRight } from 'lucide-react';
// import { useSession } from '../context/SessionContext';
// import { getCompatibility, generateMix, getMixStatus } from '../api/mixes';
// import { useWebSocket } from '../hooks/useWebSocket';
// import { Button } from '../components/ui/Button';
// import { Card } from '../components/ui/Card';
// import { Badge } from '../components/ui/Badge';
// import { ProgressBar } from '../components/ui/ProgressBar';
// import type { MixingStyle, WsProgressMessage } from '../types';

// const DECK_LABELS = ['Deck A', 'Deck B', 'Deck C'];
// const DECK_COLORS: ('blue' | 'violet' | 'cyan')[] = ['blue', 'violet', 'cyan'];

// const STYLES: { id: MixingStyle; name: string; desc: string; crossfade: string }[] = [
//   { id: 'party', name: 'PARTY MIX', desc: 'High-energy transitions with tight 4-second crossfades.', crossfade: '4s crossfade' },
//   { id: 'smooth', name: 'SMOOTH MIX', desc: 'Long 8-second crossfades for a silky DJ blend.', crossfade: '8s crossfade' },
//   { id: 'club', name: 'CLUB MIX', desc: 'Rhythm-focused 6-second transitions, beat-snapped.', crossfade: '6s crossfade' },
// ];

// function scoreColor(score: number): string {
//   if (score >= 75) return 'text-emerald-400';
//   if (score >= 50) return 'text-yellow-400';
//   return 'text-red-400';
// }

// function scoreBg(score: number): string {
//   if (score >= 75) return 'bg-emerald-500/20';
//   if (score >= 50) return 'bg-yellow-500/20';
//   return 'bg-red-500/20';
// }

// export default function MixStudio() {
//   const navigate = useNavigate();
//   const { slots, compatibility, setCompatibility, setMix, user } = useSession();
//   const [loading, setLoading] = useState(false);
//   const [generating, setGenerating] = useState(false);
//   const [mixId, setMixId] = useState<number | null>(null);
//   const [selectedStyle, setSelectedStyle] = useState<MixingStyle>('smooth');
//   const [songOrder, setSongOrder] = useState<number[]>([]);
//   const [progress, setProgress] = useState(0);
//   const [stage, setStage] = useState('');
//   const [error, setError] = useState<string | null>(null);

//   const analyzed = slots.filter((s) => s.analysis !== null);

//   // Load compatibility on mount
//   useEffect(() => {
//     if (analyzed.length < 2) return;
//     const ids = analyzed.map((s) => s.song!.id);
//     if (compatibility) {
//       setSongOrder(compatibility.recommended_order);
//       return;
//     }
//     setLoading(true);
//     getCompatibility(ids)
//       .then((result) => {
//         setCompatibility(result);
//         setSongOrder(result.recommended_order);
//       })
//       .catch(() => setError('Failed to calculate compatibility.'))
//       .finally(() => setLoading(false));
//   }, []);

//   // WebSocket for progress
//   useWebSocket(mixId, {
//     onMessage: (data) => {
//       const msg = data as WsProgressMessage;
//       if (msg.keepalive || msg.pong) return;
//       if (typeof msg.progress === 'number') {
//         setProgress(msg.progress);
//         if (msg.stage) setStage(msg.stage);
//         if (msg.progress >= 100) {
//           setGenerating(false);
//           navigate('/player');
//         }
//       }
//     },
//     onClose: () => {
//       if (generating) {
//         const poll = setInterval(async () => {
//           if (!mixId) { clearInterval(poll); return; }
//           try {
//             const mix = await getMixStatus(mixId);
//             setProgress(mix.progress);
//             if (mix.status === 'done') {
//               clearInterval(poll);
//               setGenerating(false);
//               navigate('/player');
//             } else if (mix.status === 'failed') {
//               clearInterval(poll);
//               setGenerating(false);
//               setError(mix.error_message || 'Mix generation failed.');
//             }
//           } catch { clearInterval(poll); }
//         }, 2000);
//       }
//     },
//   });

//   const handleGenerate = async () => {
//     if (songOrder.length < 2) return;
//     setGenerating(true);
//     setProgress(0);
//     setStage('Starting...');
//     setError(null);
//     try {
//       const mix = await generateMix({
//         song_order: songOrder,
//         mixing_style: selectedStyle,
//         user_id: user?.id,
//       });
//       setMix(mix);
//       setMixId(mix.id);
//     } catch (e: unknown) {
//       const msg = (e as { response?: { data?: { detail?: string } }; message?: string })
//         ?.response?.data?.detail || (e as Error)?.message || 'Generation failed';
//       setError(msg);
//       setGenerating(false);
//     }
//   };

//   if (analyzed.length < 2) {
//     return (
//       <div className="max-w-2xl mx-auto px-6 py-24 text-center">
//         <AlertCircle size={48} className="mx-auto text-gray-600 mb-4" />
//         <h2 className="text-2xl font-bold mb-3 text-gray-300">Analysis Required</h2>
//         <p className="text-gray-500 mb-6">Please upload and analyze at least 2 tracks first.</p>
//         <Button onClick={() => navigate('/studio')}>Go to Studio</Button>
//       </div>
//     );
//   }

//   return (
//     <div className="max-w-5xl mx-auto px-6 py-12">
//       <div className="text-center mb-10">
//         <h1 className="text-4xl font-black mb-3">
//           <span className="gradient-text">AI Mixing Studio</span>
//         </h1>
//         <p className="text-gray-400 text-lg">Configure your mix and let the AI generate the mashup.</p>
//       </div>

//       {error && (
//         <div className="mb-6 flex items-center gap-2 text-red-300 bg-red-500/10 border border-red-500/20 rounded-xl px-4 py-3">
//           <AlertCircle size={16} />
//           <span className="text-sm">{error}</span>
//         </div>
//       )}

//       {/* Compatibility Matrix */}
//       {loading ? (
//         <Card className="mb-6 flex items-center justify-center py-10">
//           <Loader2 className="animate-spin text-blue-400" size={32} />
//           <span className="ml-3 text-gray-400">Calculating compatibility...</span>
//         </Card>
//       ) : compatibility && (
//         <Card className="mb-6">
//           <h2 className="font-bold text-lg mb-4 flex items-center gap-2">
//             <Shuffle size={18} className="text-blue-400" />
//             Compatibility Matrix
//           </h2>
//           {/* Grid */}
//           <div className="overflow-x-auto">
//             <table className="w-full text-sm">
//               <thead>
//                 <tr>
//                   <th className="text-left p-2 text-gray-500 font-normal">Track</th>
//                   {analyzed.map((s, i) => (
//                     <th key={s.song?.id ?? i} className="p-2 text-gray-400 font-semibold">
//                       {s.file?.name?.split('.')[0].slice(0, 10) || `Track ${i + 1}`}
//                     </th>
//                   ))}
//                 </tr>
//               </thead>
//               <tbody>
//                 {analyzed.map((rowSlot, ri) => (
//                   <tr key={rowSlot.song?.id ?? ri} className="border-t border-white/5">
//                     <td className="p-2 text-gray-400 font-semibold">
//                       {rowSlot.file?.name?.split('.')[0].slice(0, 10) || `Track ${ri + 1}`}
//                     </td>
//                     {analyzed.map((colSlot, ci) => {
//                       if (ri === ci) return <td key={colSlot.song?.id ?? ci} className="p-2 text-center text-gray-700">-</td>;
//                       const aId = rowSlot.song?.id;
//                       const bId = colSlot.song?.id;
//                       const pair = compatibility.pair_scores.find(
//                         (p) => (p.song_a_id === aId && p.song_b_id === bId) ||
//                                (p.song_a_id === bId && p.song_b_id === aId)
//                       );
//                       const score = pair?.total_score ?? 0;
//                       return (
//                         <td key={colSlot.song?.id ?? ci} className="p-2 text-center">
//                           <span className={`inline-block px-2 py-0.5 rounded text-sm font-bold ${scoreBg(score)} ${scoreColor(score)}`}>
//                             {score.toFixed(0)}
//                           </span>
//                         </td>
//                       );
//                     })}
//                   </tr>
//                 ))}
//               </tbody>
//             </table>
//           </div>

//           {/* Recommended order */}
//           <div className="mt-5 p-3 bg-blue-500/5 border border-blue-500/20 rounded-lg">
//             <div className="flex items-center gap-2 text-blue-300 text-sm font-semibold mb-2">
//               <Sparkles size={14} />
//               AI Recommended Order
//               <Badge color="blue">{compatibility.overall_score.toFixed(0)} / 100</Badge>
//             </div>
//             <div className="flex items-center gap-2 flex-wrap">
//               {compatibility.recommended_order.map((songId, i) => {
//                 const slot = slots.find((s) => s.song?.id === songId);
//                 const idx = slots.findIndex((s) => s.song?.id === songId);
//                 return (
//                   <div key={songId} className="flex items-center gap-2">
//                     <span className={`px-3 py-1 rounded-lg bg-${DECK_COLORS[idx]}-500/20 text-${DECK_COLORS[idx]}-300 text-sm font-medium`}>
//                       {slot?.file?.name?.split('.')[0].slice(0, 15) || DECK_LABELS[idx]}
//                     </span>
//                     {i < compatibility.recommended_order.length - 1 && (
//                       <ArrowRight size={14} className="text-gray-600" />
//                     )}
//                   </div>
//                 );
//               })}
//             </div>
//           </div>
//         </Card>
//       )}

//       {/* Mixing Style */}
//       <Card className="mb-6">
//         <h2 className="font-bold text-lg mb-4">Mixing Style</h2>
//         <div className="grid sm:grid-cols-3 gap-3">
//           {STYLES.map((s) => (
//             <button
//               key={s.id}
//               onClick={() => setSelectedStyle(s.id)}
//               className={`text-left p-4 rounded-xl border-2 transition-all ${
//                 selectedStyle === s.id
//                   ? 'border-blue-500 bg-blue-500/10'
//                   : 'border-[#2a2a3a] bg-[#18181f] hover:border-[#3a3a5a]'
//               }`}
//             >
//               <div className="font-bold text-sm mb-1">{s.name}</div>
//               <div className="text-gray-400 text-xs leading-relaxed mb-2">{s.desc}</div>
//               <Badge color={selectedStyle === s.id ? 'blue' : 'gray'}>{s.crossfade}</Badge>
//             </button>
//           ))}
//         </div>
//       </Card>

//       {/* Generation progress */}
//       {generating && (
//         <Card className="mb-6">
//           <h2 className="font-bold text-lg mb-4 flex items-center gap-2">
//             <Loader2 size={18} className="animate-spin text-blue-400" />
//             Generating Mix...
//           </h2>
//           <ProgressBar value={progress} color="blue" label={stage} />
//           <p className="text-xs text-gray-600 mt-3">This may take 1 to 3 minutes depending on file sizes.</p>
//         </Card>
//       )}

//       {/* Generate button */}
//       {!generating && (
//         <div className="flex justify-center">
//           <Button
//             size="lg"
//             onClick={handleGenerate}
//             disabled={songOrder.length < 2 || loading}
//             className="min-w-56"
//           >
//             <Sparkles size={18} />
//             Generate Mix
//           </Button>
//         </div>
//       )}
//     </div>
//   );
// }

import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import {
  Shuffle,
  Sparkles,
  AlertCircle,
  Loader2,
  ArrowRight,
  ChevronUp,
  ChevronDown,
  RotateCcw,
} from "lucide-react";
import { useSession } from "../context/SessionContext";
import { getCompatibility, generateMix, getMixStatus } from "../api/mixes";
import { useWebSocket } from "../hooks/useWebSocket";
import type { MixingStyle, WsProgressMessage } from "../types";

const STYLES: { id: MixingStyle; name: string; desc: string; spec: string }[] =
  [
    {
      id: "smooth",
      name: "SMOOTH HARMONIC",
      desc: "Extended 8-bar beat-locked blend with gradual high-pass sweep and deep bass swap.",
      spec: "32 BEATS · HARMONIC SWEEP",
    },
    {
      id: "club",
      name: "CLUB BASS DROP",
      desc: "Tight 4-bar phrase alignment with punchy midpoint downbeat low-end swap.",
      spec: "16 BEATS · BASS DROP",
    },
    {
      id: "party",
      name: "PARTY ENERGY SLAM",
      desc: "High-energy section selection with crisp filter rise and stereo echo tail.",
      spec: "16 BEATS · EQ + ECHO SLAM",
    },
  ];

function scoreCellClass(score: number): string {
  if (score >= 75) return "bg-white text-black font-bold";
  if (score >= 50) return "bg-zinc-800 text-zinc-100 font-semibold";
  return "bg-zinc-900/90 text-zinc-500 border border-zinc-800";
}

export default function MixStudio() {
  const navigate = useNavigate();
  const { slots, compatibility, setCompatibility, setMix, user } = useSession();
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [mixId, setMixId] = useState<number | null>(null);
  const [selectedStyle, setSelectedStyle] = useState<MixingStyle>("smooth");
  const [songOrder, setSongOrder] = useState<number[]>([]);
  const [progress, setProgress] = useState(0);
  const [stage, setStage] = useState("");
  const [error, setError] = useState<string | null>(null);

  const analyzed = slots.filter((s) => s.analysis !== null && s.song !== null);

  useEffect(() => {
    if (analyzed.length < 2) return;
    const ids = analyzed.map((s) => s.song!.id);
    if (
      compatibility &&
      compatibility.recommended_order.length === ids.length
    ) {
      setSongOrder(compatibility.recommended_order);
      return;
    }
    setLoading(true);
    getCompatibility(ids)
      .then((result) => {
        setCompatibility(result);
        setSongOrder(result.recommended_order);
      })
      .catch(() => setError("Failed to calculate track compatibility."))
      .finally(() => setLoading(false));
  }, []);

  useWebSocket(mixId, {
    onMessage: (data) => {
      const msg = data as WsProgressMessage;
      if (msg.keepalive || msg.pong) return;
      if (typeof msg.progress === "number") {
        setProgress(msg.progress);
        if (msg.stage) setStage(msg.stage);
        if (msg.progress >= 100) {
          setGenerating(false);
          navigate("/player");
        }
      }
    },
    onClose: () => {
      if (generating) {
        const poll = setInterval(async () => {
          if (!mixId) {
            clearInterval(poll);
            return;
          }
          try {
            const mix = await getMixStatus(mixId);
            setProgress(mix.progress);
            if (mix.status === "done") {
              clearInterval(poll);
              setGenerating(false);
              navigate("/player");
            } else if (mix.status === "failed") {
              clearInterval(poll);
              setGenerating(false);
              setError(mix.error_message || "Mix generation failed.");
            }
          } catch {
            clearInterval(poll);
          }
        }, 2000);
      }
    },
  });

  const moveTrack = (idx: number, dir: -1 | 1) => {
    const target = idx + dir;
    if (target < 0 || target >= songOrder.length) return;
    const updated = [...songOrder];
    [updated[idx], updated[target]] = [updated[target], updated[idx]];
    setSongOrder(updated);
  };

  const handleGenerate = async () => {
    if (songOrder.length < 2) return;
    setGenerating(true);
    setProgress(0);
    setStage("Initializing DSP engine...");
    setError(null);
    try {
      const mix = await generateMix({
        song_order: songOrder,
        mixing_style: selectedStyle,
        user_id: user?.id,
      });
      setMix(mix);
      setMixId(mix.id);
    } catch (e: unknown) {
      const msg =
        (e as { response?: { data?: { detail?: string } }; message?: string })
          ?.response?.data?.detail ||
        (e as Error)?.message ||
        "Generation failed";
      setError(msg);
      setGenerating(false);
    }
  };

  if (analyzed.length < 2) {
    return (
      <div className="min-h-screen bg-[#09090b] text-[#fafafa] flex flex-col items-center justify-center px-6 py-24 text-center">
        <AlertCircle size={40} className="text-zinc-500 mb-4" />
        <h2 className="text-2xl font-bold mb-2 text-white">
          Analysis Required
        </h2>
        <p className="text-zinc-400 mb-8">
          Upload and analyze at least 2 tracks first.
        </p>
        <button
          onClick={() => navigate("/studio")}
          className="px-6 py-3.5 bg-white text-black hover:bg-zinc-200 font-semibold text-sm transition-colors cursor-pointer"
        >
          Go to Studio
        </button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#09090b] text-[#fafafa]">
      {/* Header */}
      <div className="w-full border-b border-zinc-800/90 px-6 sm:px-10 lg:px-16 py-10 lg:py-12">
        <p className="text-xs font-mono uppercase tracking-[0.2em] text-zinc-500 mb-2">
          STAGE 03 // SEQUENCING & DSP STYLE
        </p>
        <h1 className="text-4xl sm:text-5xl font-bold text-white">
          Mixing Console
        </h1>
        <p className="text-zinc-400 text-base sm:text-lg mt-2">
          Review harmonic pair scores, customize deck sequence, and select
          transition dynamics.
        </p>
      </div>

      <div className="w-full px-6 sm:px-10 lg:px-16 py-10 space-y-10">
        {error && (
          <div className="flex items-center gap-3 text-white bg-zinc-900 border border-zinc-700 px-5 py-4 text-sm">
            <AlertCircle size={18} className="shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Section 1: Compatibility Matrix & Track Sequence */}
        {loading ? (
          <div className="border border-zinc-800 bg-[#0d0d10] py-16 flex items-center justify-center gap-3 text-zinc-400 font-mono text-sm">
            <Loader2 className="animate-spin text-white" size={20} />
            <span>COMPUTING HARMONIC COMPATIBILITY MATRIX...</span>
          </div>
        ) : (
          compatibility && (
            <div className="grid lg:grid-cols-12 border border-zinc-800 bg-[#0d0d10] divide-y lg:divide-y-0 lg:divide-x divide-zinc-800">
              {/* Left 7 Cols: Compatibility Matrix */}
              <div className="lg:col-span-7 p-6 sm:p-8">
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center gap-2.5">
                    <Shuffle size={17} className="text-white" />
                    <h2 className="font-bold text-lg text-white">
                      Compatibility Matrix
                    </h2>
                  </div>
                  <span className="px-2.5 py-1 text-xs font-mono bg-zinc-900 border border-zinc-700 text-zinc-200">
                    SET SCORE: {compatibility.overall_score.toFixed(0)} / 100
                  </span>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-sm border-collapse">
                    <thead>
                      <tr className="border-b border-zinc-800">
                        <th className="text-left py-3 px-3 font-mono text-xs text-zinc-500 uppercase">
                          Track
                        </th>
                        {analyzed.map((s, i) => (
                          <th
                            key={s.song?.id ?? i}
                            className="py-3 px-3 font-mono text-xs text-zinc-300 text-center"
                          >
                            {s.file?.name?.split(".")[0].slice(0, 12) ||
                              `T${i + 1}`}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-800/70">
                      {analyzed.map((rowSlot, ri) => (
                        <tr key={rowSlot.song?.id ?? ri}>
                          <td className="py-3 px-3 font-mono text-xs text-zinc-300 font-medium">
                            {rowSlot.file?.name?.split(".")[0].slice(0, 14) ||
                              `Track ${ri + 1}`}
                          </td>
                          {analyzed.map((colSlot, ci) => {
                            if (ri === ci) {
                              return (
                                <td
                                  key={colSlot.song?.id ?? ci}
                                  className="py-3 px-3 text-center font-mono text-zinc-700"
                                >
                                  —
                                </td>
                              );
                            }
                            const aId = rowSlot.song?.id;
                            const bId = colSlot.song?.id;
                            const pair = compatibility.pair_scores.find(
                              (p) =>
                                (p.song_a_id === aId && p.song_b_id === bId) ||
                                (p.song_a_id === bId && p.song_b_id === aId),
                            );
                            const score = pair?.total_score ?? 0;
                            return (
                              <td
                                key={colSlot.song?.id ?? ci}
                                className="py-2.5 px-2 text-center"
                              >
                                <span
                                  className={`inline-block min-w-11 px-2.5 py-1 text-xs font-mono rounded ${scoreCellClass(
                                    score,
                                  )}`}
                                >
                                  {score.toFixed(0)}
                                </span>
                              </td>
                            );
                          })}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Right 5 Cols: Play Sequence (Reorderable) */}
              <div className="lg:col-span-5 p-6 sm:p-8 flex flex-col justify-between bg-[#101013]">
                <div>
                  <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center gap-2">
                      <Sparkles size={16} className="text-white" />
                      <h2 className="font-bold text-lg text-white">
                        Mix Sequence
                      </h2>
                    </div>

                    <button
                      type="button"
                      onClick={() =>
                        setSongOrder(compatibility.recommended_order)
                      }
                      className="inline-flex items-center gap-1.5 text-xs font-mono text-zinc-400 hover:text-white transition-colors cursor-pointer"
                      title="Reset to AI Optimal Order"
                    >
                      <RotateCcw size={12} />
                      AI Optimal
                    </button>
                  </div>

                  <div className="space-y-2.5">
                    {songOrder.map((songId, pos) => {
                      const slotIdx = slots.findIndex(
                        (s) => s.song?.id === songId,
                      );
                      const slot = slotIdx >= 0 ? slots[slotIdx] : undefined;
                      const trackName =
                        slot?.file?.name?.split(".")[0] ||
                        slot?.song?.original_filename ||
                        `Track ${pos + 1}`;
                      const bpm = slot?.analysis?.bpm;

                      return (
                        <div
                          key={songId}
                          className="flex items-center justify-between gap-3 px-4 py-3 bg-[#09090b] border border-zinc-800"
                        >
                          <div className="flex items-center gap-3 min-w-0">
                            <span className="font-mono text-xs font-bold px-2 py-0.5 bg-white text-black">
                              {String(pos + 1).padStart(2, "0")}
                            </span>
                            <div className="min-w-0">
                              <p className="text-sm font-medium text-white truncate">
                                {trackName}
                              </p>
                              <p className="text-[11px] font-mono text-zinc-500">
                                DECK{" "}
                                {String(
                                  (slotIdx >= 0 ? slotIdx : pos) + 1,
                                ).padStart(2, "0")}
                                {bpm ? ` · ${bpm.toFixed(1)} BPM` : ""}
                              </p>
                            </div>
                          </div>

                          <div className="flex items-center gap-1 shrink-0">
                            <button
                              type="button"
                              disabled={pos === 0}
                              onClick={() => moveTrack(pos, -1)}
                              className="p-1 text-zinc-400 hover:text-white disabled:opacity-25 cursor-pointer disabled:cursor-not-allowed"
                            >
                              <ChevronUp size={16} />
                            </button>
                            <button
                              type="button"
                              disabled={pos === songOrder.length - 1}
                              onClick={() => moveTrack(pos, 1)}
                              className="p-1 text-zinc-400 hover:text-white disabled:opacity-25 cursor-pointer disabled:cursor-not-allowed"
                            >
                              <ChevronDown size={16} />
                            </button>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>

                <p className="text-xs font-mono text-zinc-500 mt-6">
                  Use arrows to customize track order or keep AI sequence.
                </p>
              </div>
            </div>
          )
        )}

        {/* Section 2: Transition & Mixing Style */}
        <div>
          <div className="mb-4">
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-zinc-500 mb-1">
              TRANSITION PROFILE
            </p>
            <h2 className="text-xl font-bold text-white">Select Mixing Mode</h2>
          </div>

          <div className="grid md:grid-cols-3 border border-zinc-800 divide-y md:divide-y-0 md:divide-x divide-zinc-800">
            {STYLES.map((s) => {
              const active = selectedStyle === s.id;
              return (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => setSelectedStyle(s.id)}
                  className={`text-left p-6 sm:p-8 transition-colors cursor-pointer ${
                    active
                      ? "bg-white text-black"
                      : "bg-[#0d0d10] text-white hover:bg-zinc-900"
                  }`}
                >
                  <div className="flex items-center justify-between mb-3">
                    <span className="font-bold text-base tracking-wide">
                      {s.name}
                    </span>
                    <span
                      className={`w-2.5 h-2.5 rounded-full ${
                        active ? "bg-black" : "border border-zinc-600"
                      }`}
                    />
                  </div>
                  <p
                    className={`text-sm leading-relaxed mb-5 ${
                      active ? "text-zinc-800" : "text-zinc-400"
                    }`}
                  >
                    {s.desc}
                  </p>
                  <span
                    className={`inline-block px-2.5 py-1 text-[11px] font-mono uppercase tracking-wider ${
                      active
                        ? "bg-black text-white"
                        : "bg-zinc-900 text-zinc-400 border border-zinc-800"
                    }`}
                  >
                    {s.spec}
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Section 3: Progress or Generate CTA */}
        {generating ? (
          <div className="border border-zinc-700 bg-[#0d0d10] p-8">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-3">
                <Loader2 size={20} className="animate-spin text-white" />
                <span className="font-bold text-lg text-white">
                  Rendering Master Mix
                </span>
              </div>
              <span className="font-mono text-lg font-bold text-white">
                {progress}%
              </span>
            </div>

            <div className="w-full h-2.5 bg-zinc-900 border border-zinc-800 overflow-hidden mb-3">
              <div
                className="h-full bg-white transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>

            <div className="flex items-center justify-between text-xs font-mono text-zinc-400">
              <span>{stage || "Processing audio stems..."}</span>
              <span>44.1 KHZ MASTERING</span>
            </div>
          </div>
        ) : (
          <div className="pt-6 border-t border-zinc-800/90 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div className="text-xs font-mono text-zinc-500">
              READY TO RENDER {songOrder.length} TRACKS · {songOrder.length - 1}{" "}
              BEAT-LOCKED TRANSITIONS
            </div>

            <button
              type="button"
              onClick={handleGenerate}
              disabled={songOrder.length < 2 || loading}
              className="inline-flex items-center justify-center gap-3 px-9 py-4 bg-white text-black hover:bg-zinc-200 disabled:bg-zinc-900 disabled:text-zinc-600 font-semibold text-base transition-all cursor-pointer disabled:cursor-not-allowed"
            >
              <Sparkles size={18} />
              Generate Master Mix
              <ArrowRight size={18} />
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
// import { useState, useEffect, useRef } from 'react';
// import { useNavigate } from 'react-router-dom';
// import { Play, Pause, Volume2, Download, RefreshCw, AlertCircle, Music } from 'lucide-react';
// import WaveSurfer from 'wavesurfer.js';
// import { useSession } from '../context/SessionContext';
// import { getMixDownloadUrl, getMixStatus } from '../api/mixes';
// import { Card } from '../components/ui/Card';
// import { Badge } from '../components/ui/Badge';
// import { Button } from '../components/ui/Button';

// const DECK_LABELS = ['Deck A', 'Deck B', 'Deck C'];
// const DECK_COLORS: ('blue' | 'violet' | 'cyan')[] = ['blue', 'violet', 'cyan'];

// function formatTime(sec: number): string {
//   if (!sec || isNaN(sec)) return '0:00';
//   const m = Math.floor(sec / 60);
//   const s = Math.floor(sec % 60);
//   return `${m}:${s.toString().padStart(2, '0')}`;
// }

// export default function Player() {
//   const navigate = useNavigate();
//   const { mix, slots, reset } = useSession();
//   const waveRef = useRef<HTMLDivElement>(null);
//   const wsRef = useRef<WaveSurfer | null>(null);
//   const [playing, setPlaying] = useState(false);
//   const [currentTime, setCurrentTime] = useState(0);
//   const [duration, setDuration] = useState(0);
//   const [volume, setVolume] = useState(0.8);
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState<string | null>(null);
//   const [liveMix, setLiveMix] = useState(mix);

//   // Poll for mix if not done yet
//   useEffect(() => {
//     if (!mix) return;
//     if (mix.status === 'done') { setLiveMix(mix); return; }
//     // Poll
//     const interval = setInterval(async () => {
//       try {
//         const updated = await getMixStatus(mix.id);
//         setLiveMix(updated);
//         if (updated.status === 'done' || updated.status === 'failed') {
//           clearInterval(interval);
//         }
//       } catch { clearInterval(interval); }
//     }, 2000);
//     return () => clearInterval(interval);
//   }, [mix?.id, mix?.status]);

//   // Initialize WaveSurfer when mix is done
//   useEffect(() => {
//     if (!liveMix || liveMix.status !== 'done' || !waveRef.current) return;

//     // Use the actual format the backend generated (wav if FFmpeg was unavailable)
//     const actualFormat = (liveMix.output_format === 'mp3' ? 'mp3' : 'wav') as 'mp3' | 'wav';
//     const url = getMixDownloadUrl(liveMix.id, actualFormat);

//     // Destroy previous instance
//     if (wsRef.current) {
//       wsRef.current.destroy();
//       wsRef.current = null;
//     }

//     setLoading(true);
//     setError(null);

//     const ws = WaveSurfer.create({
//       container: waveRef.current,
//       waveColor: '#3b82f6',
//       progressColor: '#7c3aed',
//       cursorColor: '#06b6d4',
//       barWidth: 3,
//       barGap: 1,
//       barRadius: 2,
//       height: 80,
//       normalize: true,
//       backend: 'WebAudio',
//     });

//     ws.load(url);

//     ws.on('ready', () => {
//       setDuration(ws.getDuration());
//       setLoading(false);
//     });

//     ws.on('audioprocess', () => {
//       setCurrentTime(ws.getCurrentTime());
//     });

//     ws.on('play', () => setPlaying(true));
//     ws.on('pause', () => setPlaying(false));
//     ws.on('finish', () => setPlaying(false));

//     ws.on('error', (e) => {
//       setError('Failed to load audio. Backend may need FFmpeg for MP3 playback.');
//       setLoading(false);
//       console.error('WaveSurfer error:', e);
//     });

//     wsRef.current = ws;

//     return () => {
//       ws.destroy();
//       wsRef.current = null;
//     };
//   }, [liveMix?.id, liveMix?.status]);

//   const togglePlay = () => {
//     wsRef.current?.playPause();
//   };

//   const handleVolumeChange = (v: number) => {
//     setVolume(v);
//     wsRef.current?.setVolume(v);
//   };

//   const handleDownload = (format: 'mp3' | 'wav') => {
//     if (!liveMix) return;
//     const url = getMixDownloadUrl(liveMix.id, format);
//     const a = document.createElement('a');
//     a.href = url;
//     a.download = `neuralmix-${liveMix.mixing_style}.${format}`;
//     a.click();
//   };

//   if (!mix) {
//     return (
//       <div className="max-w-2xl mx-auto px-6 py-24 text-center">
//         <AlertCircle size={48} className="mx-auto text-gray-600 mb-4" />
//         <h2 className="text-2xl font-bold mb-3 text-gray-300">No Mix Generated</h2>
//         <p className="text-gray-500 mb-6">Go to the Mix Studio to create a mashup first.</p>
//         <Button onClick={() => navigate('/mix')}>Go to Mix Studio</Button>
//       </div>
//     );
//   }

//   if (liveMix?.status === 'failed') {
//     return (
//       <div className="max-w-2xl mx-auto px-6 py-24 text-center">
//         <AlertCircle size={48} className="mx-auto text-red-500 mb-4" />
//         <h2 className="text-2xl font-bold mb-3">Mix Failed</h2>
//         <p className="text-gray-400 mb-2">{liveMix.error_message || 'Generation error.'}</p>
//         <Button onClick={() => navigate('/mix')} className="mt-4">Try Again</Button>
//       </div>
//     );
//   }

//   return (
//     <div className="max-w-4xl mx-auto px-6 py-12">
//       <div className="text-center mb-10">
//         <h1 className="text-4xl font-black mb-3">
//           <span className="gradient-text">Your Mix is Ready</span>
//         </h1>
//         {liveMix?.mix_name && <p className="text-gray-400 text-lg">{liveMix.mix_name}</p>}
//       </div>

//       {/* Mix info badges */}
//       <div className="flex flex-wrap justify-center gap-3 mb-8">
//         {liveMix?.mixing_style && (
//           <Badge color="blue">{liveMix.mixing_style.toUpperCase()} STYLE</Badge>
//         )}
//         {liveMix?.compatibility_score && (
//           <Badge color="green">Compatibility: {liveMix.compatibility_score.toFixed(0)}/100</Badge>
//         )}
//         {liveMix?.duration && (
//           <Badge color="gray">{formatTime(liveMix.duration)} total</Badge>
//         )}
//       </div>

//       {/* Waveform Player */}
//       <Card glow="blue" className="mb-6">
//         <div className="mb-4">
//           <div ref={waveRef} className="w-full" />
//           {loading && (
//             <div className="text-center py-8 text-gray-500">
//               <Music size={28} className="mx-auto mb-2 animate-pulse text-blue-400" />
//               <p className="text-sm">Loading waveform...</p>
//             </div>
//           )}
//           {error && (
//             <div className="text-center py-4 text-red-400 text-sm">{error}</div>
//           )}
//         </div>

//         {/* Time display */}
//         <div className="flex justify-between text-xs text-gray-500 font-mono mb-4">
//           <span>{formatTime(currentTime)}</span>
//           <span>{formatTime(duration)}</span>
//         </div>

//         {/* Controls */}
//         <div className="flex items-center justify-between">
//           <button
//             onClick={togglePlay}
//             disabled={loading}
//             className="w-12 h-12 rounded-full bg-blue-600 hover:bg-blue-500 disabled:opacity-40 flex items-center justify-center transition-colors"
//           >
//             {playing ? <Pause size={22} className="text-white" /> : <Play size={22} className="text-white ml-0.5" />}
//           </button>

//           {/* Volume */}
//           <div className="flex items-center gap-2">
//             <Volume2 size={16} className="text-gray-400" />
//             <input
//               type="range"
//               min="0"
//               max="1"
//               step="0.01"
//               value={volume}
//               onChange={(e) => handleVolumeChange(Number(e.target.value))}
//               className="w-24 accent-blue-500"
//             />
//           </div>
//         </div>
//       </Card>

//       {/* Transition timeline */}
//       {liveMix?.transitions && liveMix.transitions.length > 0 && (
//         <Card className="mb-6">
//           <h3 className="font-bold mb-4 text-sm text-gray-400 uppercase tracking-widest">Transition Timeline</h3>
//           <div className="space-y-3">
//             {liveMix.transitions.map((t, i) => {
//               const srcIdx = slots.findIndex((s) => s.song?.id === t.source_song_id);
//               const tgtIdx = slots.findIndex((s) => s.song?.id === t.target_song_id);
//               return (
//                 <div key={i} className="flex items-center gap-3 text-sm">
//                   <span className={`px-2 py-0.5 rounded bg-${DECK_COLORS[srcIdx] || 'blue'}-500/20 text-${DECK_COLORS[srcIdx] || 'blue'}-300 text-xs font-medium`}>
//                     {slots[srcIdx]?.file?.name?.split('.')[0].slice(0, 12) || DECK_LABELS[srcIdx] || 'Track'}
//                   </span>
//                   <span className="text-gray-600">→</span>
//                   <span className={`px-2 py-0.5 rounded bg-${DECK_COLORS[tgtIdx] || 'violet'}-500/20 text-${DECK_COLORS[tgtIdx] || 'violet'}-300 text-xs font-medium`}>
//                     {slots[tgtIdx]?.file?.name?.split('.')[0].slice(0, 12) || DECK_LABELS[tgtIdx] || 'Track'}
//                   </span>
//                   <span className="text-gray-500 text-xs ml-auto">
//                     at {formatTime(t.transition_start ?? 0)} · {t.transition_duration}s fade
//                   </span>
//                 </div>
//               );
//             })}
//           </div>
//         </Card>
//       )}

//       {/* Downloads */}
//       <Card className="mb-8">
//         <h3 className="font-bold mb-4">Download Your Mix</h3>
//         <div className="flex gap-3 flex-wrap">
//           {liveMix?.output_format === 'mp3' ? (
//             <>
//               <Button onClick={() => handleDownload('mp3')} disabled={liveMix?.status !== 'done'}>
//                 <Download size={16} />
//                 Download MP3
//               </Button>
//               <Button variant="ghost" onClick={() => handleDownload('wav')} disabled={liveMix?.status !== 'done'}>
//                 <Download size={16} />
//                 Download WAV
//               </Button>
//             </>
//           ) : (
//             /* FFmpeg not available — only WAV was generated */
//             <Button onClick={() => handleDownload('wav')} disabled={liveMix?.status !== 'done'}>
//               <Download size={16} />
//               Download WAV
//             </Button>
//           )}
//         </div>
//         {liveMix?.output_format !== 'mp3' && (
//           <p className="text-xs text-yellow-400/70 mt-3">
//             MP3 export requires FFmpeg. Install FFmpeg and regenerate the mix to download as MP3.
//           </p>
//         )}
//       </Card>

//       {/* New mix */}
//       <div className="text-center">
//         <button
//           onClick={() => { reset(); navigate('/studio'); }}
//           className="inline-flex items-center gap-2 text-gray-500 hover:text-gray-300 text-sm transition-colors"
//         >
//           <RefreshCw size={14} />
//           Create a New Mix
//         </button>
//       </div>
//     </div>
//   );
// }

import { useState, useEffect, useRef } from "react";
import { useNavigate } from "react-router-dom";
import {
  Play,
  Pause,
  Volume2,
  VolumeX,
  Download,
  RefreshCw,
  AlertCircle,
  Disc3,
} from "lucide-react";
import WaveSurfer from "wavesurfer.js";
import { useSession } from "../context/SessionContext";
import { getMixDownloadUrl, getMixStatus } from "../api/mixes";

function formatTime(sec: number): string {
  if (!sec || isNaN(sec)) return "0:00";
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

export default function Player() {
  const navigate = useNavigate();
  const { mix, slots, reset } = useSession();
  const waveRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WaveSurfer | null>(null);
  const [playing, setPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(0.85);
  const [muted, setMuted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [liveMix, setLiveMix] = useState(mix);

  useEffect(() => {
    if (!mix) return;
    if (mix.status === "done") {
      setLiveMix(mix);
      return;
    }
    const interval = setInterval(async () => {
      try {
        const updated = await getMixStatus(mix.id);
        setLiveMix(updated);
        if (updated.status === "done" || updated.status === "failed") {
          clearInterval(interval);
        }
      } catch {
        clearInterval(interval);
      }
    }, 2000);
    return () => clearInterval(interval);
  }, [mix?.id, mix?.status]);

  useEffect(() => {
    if (!liveMix || liveMix.status !== "done" || !waveRef.current) return;

    const actualFormat = (liveMix.output_format === "mp3" ? "mp3" : "wav") as
      | "mp3"
      | "wav";
    const url = getMixDownloadUrl(liveMix.id, actualFormat);

    if (wsRef.current) {
      wsRef.current.destroy();
      wsRef.current = null;
    }

    setLoading(true);
    setError(null);

    const ws = WaveSurfer.create({
      container: waveRef.current,
      waveColor: "#3f3f46",
      progressColor: "#fafafa",
      cursorColor: "#ffffff",
      cursorWidth: 2,
      barWidth: 2,
      barGap: 2,
      barRadius: 0,
      height: 110,
      normalize: true,
      backend: "WebAudio",
    });

    ws.load(url);

    ws.on("ready", () => {
      setDuration(ws.getDuration());
      ws.setVolume(volume);
      setLoading(false);
    });

    ws.on("audioprocess", () => {
      setCurrentTime(ws.getCurrentTime());
    });

    ws.on("play", () => setPlaying(true));
    ws.on("pause", () => setPlaying(false));
    ws.on("finish", () => setPlaying(false));

    ws.on("error", (e) => {
      setError("Failed to decode audio stream.");
      setLoading(false);
      console.error("WaveSurfer error:", e);
    });

    wsRef.current = ws;

    return () => {
      ws.destroy();
      wsRef.current = null;
    };
  }, [liveMix?.id, liveMix?.status]);

  const togglePlay = () => {
    wsRef.current?.playPause();
  };

  const handleVolumeChange = (v: number) => {
    setVolume(v);
    setMuted(v === 0);
    wsRef.current?.setVolume(v);
  };

  const toggleMute = () => {
    if (!wsRef.current) return;
    if (muted) {
      const restore = volume > 0 ? volume : 0.85;
      setVolume(restore);
      setMuted(false);
      wsRef.current.setVolume(restore);
    } else {
      setMuted(true);
      wsRef.current.setVolume(0);
    }
  };

  const handleDownload = (format: "mp3" | "wav") => {
    if (!liveMix) return;
    const url = getMixDownloadUrl(liveMix.id, format);
    const a = document.createElement("a");
    a.href = url;
    a.download = `neuralmix-${liveMix.mixing_style}.${format}`;
    a.click();
  };

  if (!mix) {
    return (
      <div className="min-h-screen bg-[#09090b] text-[#fafafa] flex flex-col items-center justify-center px-6 py-24 text-center">
        <AlertCircle size={40} className="text-zinc-500 mb-4" />
        <h2 className="text-2xl font-bold mb-2 text-white">
          No Master Mix Available
        </h2>
        <p className="text-zinc-400 mb-8">
          Configure your sequence in the Mixing Console first.
        </p>
        <button
          onClick={() => navigate("/mix")}
          className="px-6 py-3.5 bg-white text-black hover:bg-zinc-200 font-semibold text-sm transition-colors cursor-pointer"
        >
          Go to Mix Studio
        </button>
      </div>
    );
  }

  if (liveMix?.status === "failed") {
    return (
      <div className="min-h-screen bg-[#09090b] text-[#fafafa] flex flex-col items-center justify-center px-6 py-24 text-center">
        <AlertCircle size={40} className="text-white mb-4" />
        <h2 className="text-2xl font-bold mb-2 text-white">Render Failed</h2>
        <p className="text-zinc-400 mb-8">
          {liveMix.error_message || "Audio processing error."}
        </p>
        <button
          onClick={() => navigate("/mix")}
          className="px-6 py-3.5 bg-white text-black hover:bg-zinc-200 font-semibold text-sm transition-colors cursor-pointer"
        >
          Return to Mix Studio
        </button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#09090b] text-[#fafafa]">
      {/* Top Header */}
      <div className="w-full border-b border-zinc-800/90 px-6 sm:px-10 lg:px-16 py-10 lg:py-12">
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
          <div>
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-zinc-500 mb-2">
              STAGE 04 // MASTER OUTPUT
            </p>
            <h1 className="text-4xl sm:text-5xl font-bold text-white">
              {liveMix?.mix_name || "Master Mix"}
            </h1>
          </div>

          {/* Metadata Pills */}
          <div className="flex flex-wrap items-center gap-3 font-mono text-xs">
            {liveMix?.mixing_style && (
              <span className="px-3 py-1.5 bg-white text-black font-bold uppercase">
                {liveMix.mixing_style} MODE
              </span>
            )}
            {liveMix?.compatibility_score && (
              <span className="px-3 py-1.5 bg-zinc-900 border border-zinc-700 text-zinc-200">
                HARMONY: {liveMix.compatibility_score.toFixed(0)}/100
              </span>
            )}
            {liveMix?.duration && (
              <span className="px-3 py-1.5 bg-zinc-900 border border-zinc-700 text-zinc-200">
                LENGTH: {formatTime(liveMix.duration)}
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Main Player & Timeline */}
      <div className="w-full px-6 sm:px-10 lg:px-16 py-10 space-y-10">
        {/* Waveform Console */}
        <div className="border border-zinc-800 bg-[#0d0d10]">
          <div className="p-6 sm:p-10">
            <div ref={waveRef} className="w-full" />

            {loading && (
              <div className="py-12 flex flex-col items-center justify-center text-zinc-400 font-mono text-xs gap-3">
                <Disc3 size={28} className="animate-spin text-white" />
                <span>DECODING MASTER WAVEFORM...</span>
              </div>
            )}

            {error && (
              <div className="py-6 text-center text-zinc-300 font-mono text-sm">
                {error}
              </div>
            )}
          </div>

          {/* Transport Bar */}
          <div className="px-6 sm:px-10 py-5 border-t border-zinc-800 bg-[#111114] flex flex-wrap items-center justify-between gap-6">
            <div className="flex items-center gap-5">
              <button
                type="button"
                onClick={togglePlay}
                disabled={loading}
                className="w-14 h-14 bg-white text-black hover:bg-zinc-200 disabled:bg-zinc-800 disabled:text-zinc-600 flex items-center justify-center transition-colors cursor-pointer disabled:cursor-not-allowed"
              >
                {playing ? (
                  <Pause size={22} />
                ) : (
                  <Play size={22} className="ml-0.5" />
                )}
              </button>

              <div className="font-mono">
                <span className="text-xl font-bold text-white">
                  {formatTime(currentTime)}
                </span>
                <span className="text-zinc-600 mx-2">/</span>
                <span className="text-sm text-zinc-400">
                  {formatTime(duration)}
                </span>
              </div>
            </div>

            {/* Volume Control */}
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={toggleMute}
                className="text-zinc-400 hover:text-white transition-colors cursor-pointer"
              >
                {muted || volume === 0 ? (
                  <VolumeX size={18} />
                ) : (
                  <Volume2 size={18} />
                )}
              </button>
              <input
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={muted ? 0 : volume}
                onChange={(e) => handleVolumeChange(Number(e.target.value))}
                className="w-28 accent-white cursor-pointer"
              />
            </div>
          </div>
        </div>

        {/* Bottom Split: Transition Cue Sheet + Export Actions */}
        <div className="grid lg:grid-cols-12 border border-zinc-800 bg-[#0d0d10] divide-y lg:divide-y-0 lg:divide-x divide-zinc-800">
          {/* Transition Cue Sheet */}
          <div className="lg:col-span-7 p-6 sm:p-8">
            <h3 className="font-mono text-xs uppercase tracking-[0.2em] text-zinc-500 mb-6">
              TRANSITION CUE SHEET
            </h3>

            {liveMix?.transitions && liveMix.transitions.length > 0 ? (
              <div className="divide-y divide-zinc-800/80 border border-zinc-800">
                {liveMix.transitions.map((t, i) => {
                  const srcIdx = slots.findIndex(
                    (s) => s.song?.id === t.source_song_id,
                  );
                  const tgtIdx = slots.findIndex(
                    (s) => s.song?.id === t.target_song_id,
                  );
                  const srcName =
                    slots[srcIdx]?.file?.name?.split(".")[0].slice(0, 18) ||
                    `DECK ${String((srcIdx >= 0 ? srcIdx : i) + 1).padStart(2, "0")}`;
                  const tgtName =
                    slots[tgtIdx]?.file?.name?.split(".")[0].slice(0, 18) ||
                    `DECK ${String((tgtIdx >= 0 ? tgtIdx : i + 1) + 1).padStart(2, "0")}`;

                  return (
                    <div
                      key={i}
                      className="flex flex-wrap items-center justify-between gap-4 px-4 py-3.5 bg-[#09090b]"
                    >
                      <div className="flex items-center gap-3 text-sm">
                        <span className="font-mono text-xs text-zinc-500">
                          {String(i + 1).padStart(2, "0")}
                        </span>
                        <span className="font-medium text-white">
                          {srcName}
                        </span>
                        <span className="text-zinc-600">→</span>
                        <span className="font-medium text-white">
                          {tgtName}
                        </span>
                      </div>

                      <div className="font-mono text-xs text-zinc-400">
                        @{formatTime(t.transition_start ?? 0)} ·{" "}
                        {t.transition_duration}s EQ BLEND
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="text-sm text-zinc-500 font-mono">
                No transition metadata recorded.
              </p>
            )}
          </div>

          {/* Download & Reset */}
          <div className="lg:col-span-5 p-6 sm:p-8 flex flex-col justify-between bg-[#101013]">
            <div>
              <h3 className="font-mono text-xs uppercase tracking-[0.2em] text-zinc-500 mb-3">
                MASTER EXPORT
              </h3>
              <p className="text-sm text-zinc-400 mb-6">
                Download the loudness-normalized master file in compressed MP3
                or lossless WAV format.
              </p>

              <div className="flex flex-col sm:flex-row gap-3">
                <button
                  type="button"
                  onClick={() => handleDownload("mp3")}
                  disabled={liveMix?.status !== "done"}
                  className="flex-1 inline-flex items-center justify-center gap-2 px-5 py-3.5 bg-white text-black hover:bg-zinc-200 disabled:opacity-40 font-semibold text-sm transition-colors cursor-pointer"
                >
                  <Download size={16} />
                  Download MP3
                </button>

                <button
                  type="button"
                  onClick={() => handleDownload("wav")}
                  disabled={liveMix?.status !== "done"}
                  className="flex-1 inline-flex items-center justify-center gap-2 px-5 py-3.5 bg-zinc-900 hover:bg-zinc-800 text-white border border-zinc-700 disabled:opacity-40 font-semibold text-sm transition-colors cursor-pointer"
                >
                  <Download size={16} />
                  Download WAV
                </button>
              </div>
            </div>

            <div className="pt-8 mt-8 border-t border-zinc-800">
              <button
                type="button"
                onClick={() => {
                  reset();
                  navigate("/studio");
                }}
                className="inline-flex items-center gap-2 text-xs font-mono uppercase tracking-wider text-zinc-400 hover:text-white transition-colors cursor-pointer"
              >
                <RefreshCw size={14} />
                Start New Session
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
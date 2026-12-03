// import { useState, useRef, useCallback } from 'react';
// import { useNavigate } from 'react-router-dom';
// import { Upload, X, Music, Play, Pause, Loader2, AlertCircle, CheckCircle2, Plus } from 'lucide-react';
// import { useSession } from '../context/SessionContext';
// import { uploadSongs, analyzeSong } from '../api/songs';
// import { Button } from '../components/ui/Button';
// import { Badge } from '../components/ui/Badge';

// const DECK_COLORS = [
//   { accent: 'blue', border: 'border-blue-500/40', bg: 'bg-blue-500/5', label: 'Deck A', glow: 'hover:border-blue-500/60' },
//   { accent: 'violet', border: 'border-violet-500/40', bg: 'bg-violet-500/5', label: 'Deck B', glow: 'hover:border-violet-500/60' },
//   { accent: 'cyan', border: 'border-cyan-500/40', bg: 'bg-cyan-500/5', label: 'Deck C (optional)', glow: 'hover:border-cyan-500/60' },
// ];

// const MAX_MB = Number(import.meta.env.VITE_MAX_UPLOAD_MB || 50);
// const ALLOWED_EXT = ['.mp3', '.wav'];

// function formatBytes(bytes: number): string {
//   if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
//   return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
// }

// function formatDuration(sec: number | null): string {
//   if (!sec) return '--:--';
//   const m = Math.floor(sec / 60);
//   const s = Math.floor(sec % 60);
//   return `${m}:${s.toString().padStart(2, '0')}`;
// }

// function DeckCard({ index }: { index: number }) {
//   const { slots, setSlot } = useSession();
//   const slot = slots[index];
//   const deck = DECK_COLORS[index];
//   const [dragging, setDragging] = useState(false);
//   const [error, setError] = useState<string | null>(null);
//   const [playing, setPlaying] = useState(false);
//   const fileInputRef = useRef<HTMLInputElement>(null);
//   const audioRef = useRef<HTMLAudioElement | null>(null);
//   const [previewUrl, setPreviewUrl] = useState<string | null>(null);

//   const handleFile = useCallback((file: File) => {
//     setError(null);
//     const ext = '.' + file.name.split('.').pop()?.toLowerCase();
//     if (!ALLOWED_EXT.includes(ext)) {
//       setError(`Unsupported format. Use MP3 or WAV.`);
//       return;
//     }
//     if (file.size > MAX_MB * 1024 * 1024) {
//       setError(`File too large. Max ${MAX_MB} MB.`);
//       return;
//     }
//     const url = URL.createObjectURL(file);
//     setPreviewUrl(url);
//     setSlot(index, { file, song: null, analysis: null });
//     setPlaying(false);
//   }, [index, setSlot]);

//   const handleDrop = (e: React.DragEvent) => {
//     e.preventDefault();
//     setDragging(false);
//     const file = e.dataTransfer.files[0];
//     if (file) handleFile(file);
//   };

//   const handlePlayPause = () => {
//     if (!previewUrl) return;
//     if (!audioRef.current) {
//       audioRef.current = new Audio(previewUrl);
//       audioRef.current.onended = () => setPlaying(false);
//     }
//     if (playing) {
//       audioRef.current.pause();
//       setPlaying(false);
//     } else {
//       audioRef.current.play();
//       setPlaying(true);
//     }
//   };

//   const handleRemove = () => {
//     if (audioRef.current) { audioRef.current.pause(); audioRef.current = null; }
//     if (previewUrl) URL.revokeObjectURL(previewUrl);
//     setPreviewUrl(null);
//     setPlaying(false);
//     setError(null);
//     setSlot(index, { file: null, song: null, analysis: null });
//   };

//   const hasFile = !!slot.file;
//   const hasAnalysis = !!slot.analysis;

//   return (
//     <div
//       className={`relative border-2 rounded-2xl transition-all duration-200 ${deck.border} ${deck.bg} ${deck.glow} ${dragging ? 'scale-[1.02] border-opacity-100' : ''}`}
//       onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
//       onDragLeave={() => setDragging(false)}
//       onDrop={handleDrop}
//     >
//       <input
//         ref={fileInputRef}
//         type="file"
//         accept=".mp3,.wav,audio/*"
//         className="hidden"
//         onChange={(e) => { const f = e.target.files?.[0]; if (f) handleFile(f); }}
//       />

//       {/* Deck header */}
//       <div className="flex items-center justify-between p-4 border-b border-white/5">
//         <div className="flex items-center gap-2">
//           <div className={`w-2 h-2 rounded-full bg-${deck.accent}-400`} />
//           <span className={`font-bold text-${deck.accent}-300 text-sm tracking-widest uppercase`}>{deck.label}</span>
//         </div>
//         {hasAnalysis && (
//           <Badge color="green">
//             <CheckCircle2 size={10} className="mr-1" />
//             Analyzed
//           </Badge>
//         )}
//         {hasFile && !hasAnalysis && <Badge color="yellow">Ready</Badge>}
//       </div>

//       {/* Content */}
//       <div className="p-5">
//         {!hasFile ? (
//           <button
//             onClick={() => fileInputRef.current?.click()}
//             className="w-full h-36 flex flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed border-white/10 hover:border-white/30 text-gray-500 hover:text-gray-300 transition-all cursor-pointer"
//           >
//             <Upload size={28} />
//             <div className="text-sm text-center">
//               <span className="font-semibold">Click to upload</span> or drag & drop
//               <br />
//               <span className="text-xs text-gray-600">MP3, WAV — max {MAX_MB} MB</span>
//             </div>
//           </button>
//         ) : (
//           <div className="space-y-3">
//             <div className="flex items-start gap-3 bg-white/5 rounded-lg p-3">
//               <div className={`w-10 h-10 rounded-lg bg-${deck.accent}-500/20 flex items-center justify-center flex-shrink-0`}>
//                 <Music size={18} className={`text-${deck.accent}-400`} />
//               </div>
//               <div className="flex-1 min-w-0">
//                 <p className="font-semibold text-sm text-white truncate">{slot.file!.name}</p>
//                 <div className="flex items-center gap-3 mt-1">
//                   <span className="text-xs text-gray-500">{formatBytes(slot.file!.size)}</span>
//                   {slot.song?.duration && (
//                     <span className="text-xs text-gray-500">{formatDuration(slot.song.duration)}</span>
//                   )}
//                   {slot.analysis?.bpm && (
//                     <span className="text-xs text-gray-400 font-mono">{slot.analysis.bpm.toFixed(1)} BPM</span>
//                   )}
//                 </div>
//               </div>
//               <button onClick={handleRemove} className="text-gray-600 hover:text-red-400 transition-colors ml-2">
//                 <X size={16} />
//               </button>
//             </div>

//             <button
//               onClick={handlePlayPause}
//               className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors bg-white/5 hover:bg-white/10 text-${deck.accent}-300`}
//             >
//               {playing ? <Pause size={14} /> : <Play size={14} />}
//               {playing ? 'Pause Preview' : 'Preview'}
//             </button>
//           </div>
//         )}

//         {error && (
//           <div className="mt-3 flex items-center gap-2 text-red-400 bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2 text-sm">
//             <AlertCircle size={14} />
//             {error}
//           </div>
//         )}
//       </div>
//     </div>
//   );
// }

// export default function Studio() {
//   const navigate = useNavigate();
//   const { slots, setSlot, user } = useSession();
//   const [loading, setLoading] = useState(false);
//   const [error, setError] = useState<string | null>(null);
//   const [progress, setProgress] = useState<string>('');
//   const [showThird, setShowThird] = useState(false);

//   // Slots that actually have a file loaded
//   const loadedSlots = slots
//     .map((s, i) => ({ ...s, index: i }))
//     .filter((s) => s.file !== null);

//   const canAnalyze = loadedSlots.length >= 2;
//   const activeDeckCount = showThird ? 3 : 2;

//   const handleAnalyze = async () => {
//     setLoading(true);
//     setError(null);
//     try {
//       // Only upload slots that have a file
//       const activeSlots = slots
//         .map((s, i) => ({ ...s, index: i }))
//         .filter((s, i) => s.file !== null && (!showThird ? i < 2 : true));

//       setProgress('Uploading files...');
//       const files = activeSlots.map((s) => s.file!);
//       const songs = await uploadSongs(files, user?.id);

//       // Map songs back to their original slot index
//       songs.forEach((song, uploadIdx) => {
//         const slotIndex = activeSlots[uploadIdx].index;
//         setSlot(slotIndex, { song });
//       });

//       // Analyze each
//       for (let i = 0; i < songs.length; i++) {
//         const slotIndex = activeSlots[i].index;
//         setProgress(`Analyzing track ${i + 1} of ${songs.length}...`);
//         const analysis = await analyzeSong(songs[i].id);
//         setSlot(slotIndex, { analysis });
//       }

//       setProgress('');
//       navigate('/analysis');
//     } catch (e: unknown) {
//       const msg = (e as { response?: { data?: { detail?: string } }; message?: string })
//         ?.response?.data?.detail || (e as Error)?.message || 'Upload failed';
//       setError(msg);
//     } finally {
//       setLoading(false);
//     }
//   };

//   return (
//     <div className="max-w-6xl mx-auto px-6 py-12">
//       {/* Header */}
//       <div className="text-center mb-10">
//         <h1 className="text-4xl font-black mb-3">
//           <span className="gradient-text">DJ Studio</span>
//         </h1>
//         <p className="text-gray-400 text-lg">Load 2 or 3 tracks into the decks to begin.</p>
//       </div>

//       {/* Decks */}
//       <div className={`grid gap-5 mb-6 ${activeDeckCount === 3 ? 'md:grid-cols-3' : 'md:grid-cols-2 max-w-3xl mx-auto'}`}>
//         {Array.from({ length: activeDeckCount }).map((_, i) => (
//           <DeckCard key={i} index={i} />
//         ))}
//       </div>

//       {/* Add / remove third deck */}
//       <div className="flex justify-center mb-6">
//         {!showThird ? (
//           <button
//             onClick={() => setShowThird(true)}
//             className="flex items-center gap-2 px-4 py-2 rounded-lg border border-dashed border-cyan-500/30 text-cyan-400/70 hover:text-cyan-300 hover:border-cyan-500/60 text-sm transition-colors"
//           >
//             <Plus size={14} />
//             Add a third track (optional)
//           </button>
//         ) : (
//           <button
//             onClick={() => { setShowThird(false); setSlot(2, { file: null, song: null, analysis: null }); }}
//             className="flex items-center gap-2 px-4 py-2 rounded-lg border border-dashed border-white/10 text-gray-600 hover:text-gray-400 text-sm transition-colors"
//           >
//             <X size={14} />
//             Remove third deck
//           </button>
//         )}
//       </div>

//       {/* Error */}
//       {error && (
//         <div className="mb-5 flex items-center gap-2 text-red-300 bg-red-500/10 border border-red-500/20 rounded-xl px-4 py-3">
//           <AlertCircle size={16} />
//           <span className="text-sm">{error}</span>
//         </div>
//       )}

//       {/* Progress */}
//       {loading && progress && (
//         <div className="mb-5 flex items-center gap-2 text-blue-300 bg-blue-500/10 border border-blue-500/20 rounded-xl px-4 py-3">
//           <Loader2 size={16} className="animate-spin" />
//           <span className="text-sm">{progress}</span>
//         </div>
//       )}

//       {/* Action */}
//       <div className="flex justify-center">
//         <Button
//           size="lg"
//           onClick={handleAnalyze}
//           disabled={!canAnalyze || loading}
//           loading={loading}
//           className="min-w-56"
//         >
//           {loading ? 'Analyzing...' : `Analyze ${loadedSlots.length} Song${loadedSlots.length !== 1 ? 's' : ''} →`}
//         </Button>
//       </div>

//       {!canAnalyze && (
//         <p className="text-center text-gray-600 text-sm mt-3">
//           Add files to at least 2 decks to continue.
//         </p>
//       )}
//     </div>
//   );
// }

import { useState, useRef, useCallback, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import {
  Upload,
  X,
  Music,
  Play,
  Pause,
  Loader2,
  AlertCircle,
  CheckCircle2,
  Plus,
  Trash2,
  ArrowRight,
  FolderUp,
} from "lucide-react";
import { useSession } from "../context/SessionContext";
import { uploadSongs, analyzeSong } from "../api/songs";

const MAX_MB = Number(import.meta.env.VITE_MAX_UPLOAD_MB || 50);
const MAX_DECKS = 10;
const ALLOWED_EXT = [".mp3", ".wav"];

function formatBytes(bytes: number): string {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function formatDuration(sec: number | null): string {
  if (!sec) return "--:--";
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

function formatDeckNumber(index: number): string {
  return `DECK ${String(index + 1).padStart(2, "0")}`;
}

function DeckCard({
  index,
  canRemoveDeck,
  onRemoveDeck,
}: {
  index: number;
  canRemoveDeck: boolean;
  onRemoveDeck: () => void;
}) {
  const { slots, setSlot } = useSession();
  const slot = slots[index];
  const [dragging, setDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [playing, setPlaying] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  const handleFile = useCallback(
    (file: File) => {
      setError(null);
      const ext = "." + file.name.split(".").pop()?.toLowerCase();
      if (!ALLOWED_EXT.includes(ext)) {
        setError("Unsupported format. Upload MP3 or WAV.");
        return;
      }
      if (file.size > MAX_MB * 1024 * 1024) {
        setError(`File exceeds ${MAX_MB} MB limit.`);
        return;
      }
      if (audioRef.current) {
        audioRef.current.pause();
        audioRef.current = null;
      }
      if (previewUrl) URL.revokeObjectURL(previewUrl);

      const url = URL.createObjectURL(file);
      setPreviewUrl(url);
      setSlot(index, { file, song: null, analysis: null });
      setPlaying(false);
    },
    [index, previewUrl, setSlot],
  );

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  };

  const handlePlayPause = () => {
    if (!previewUrl) return;
    if (!audioRef.current) {
      audioRef.current = new Audio(previewUrl);
      audioRef.current.onended = () => setPlaying(false);
    }
    if (playing) {
      audioRef.current.pause();
      setPlaying(false);
    } else {
      audioRef.current.play();
      setPlaying(true);
    }
  };

  const handleClearTrack = () => {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current = null;
    }
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(null);
    setPlaying(false);
    setError(null);
    setSlot(index, { file: null, song: null, analysis: null });
  };

  if (!slot) return null;

  const hasFile = !!slot.file;
  const hasAnalysis = !!slot.analysis;

  return (
    <div
      className={`relative flex flex-col justify-between border transition-colors duration-150 bg-[#0d0d10] ${
        dragging
          ? "border-white bg-zinc-900"
          : hasFile
            ? "border-zinc-700"
            : "border-zinc-800 hover:border-zinc-700"
      }`}
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
    >
      <input
        ref={fileInputRef}
        type="file"
        accept=".mp3,.wav,audio/mpeg,audio/wav,audio/*"
        className="hidden"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) handleFile(f);
          e.target.value = "";
        }}
      />

      {/* Deck Top Strip */}
      <div className="flex items-center justify-between px-5 py-3.5 border-b border-zinc-800/90 bg-[#111114]">
        <div className="flex items-center gap-2.5">
          <span
            className={`w-2 h-2 rounded-full ${
              hasAnalysis ? "bg-white" : hasFile ? "bg-zinc-400" : "bg-zinc-700"
            }`}
          />
          <span className="font-mono text-xs font-semibold tracking-[0.18em] text-zinc-200">
            {formatDeckNumber(index)}
          </span>
        </div>

        <div className="flex items-center gap-2">
          {hasAnalysis && (
            <span className="inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-mono uppercase bg-white text-black font-semibold rounded">
              <CheckCircle2 size={11} />
              Analyzed
            </span>
          )}
          {hasFile && !hasAnalysis && (
            <span className="px-2 py-0.5 text-[11px] font-mono uppercase bg-zinc-800 text-zinc-300 border border-zinc-700 rounded">
              Loaded
            </span>
          )}
          {canRemoveDeck && (
            <button
              type="button"
              onClick={onRemoveDeck}
              title="Remove Deck"
              className="p-1 text-zinc-600 hover:text-zinc-200 transition-colors cursor-pointer"
            >
              <Trash2 size={14} />
            </button>
          )}
        </div>
      </div>

      {/* Deck Body */}
      <div className="p-6 flex-1 flex flex-col justify-center">
        {!hasFile ? (
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="w-full h-44 flex flex-col items-center justify-center gap-3 border border-dashed border-zinc-800 hover:border-zinc-500 bg-[#09090b]/60 hover:bg-zinc-900/50 text-zinc-500 hover:text-zinc-200 transition-all cursor-pointer"
          >
            <Upload size={24} strokeWidth={1.75} />
            <div className="text-center px-4">
              <p className="text-sm font-medium text-zinc-300">
                Drop audio file or click to browse
              </p>
              <p className="text-xs font-mono text-zinc-600 mt-1">
                MP3 / WAV · MAX {MAX_MB} MB
              </p>
            </div>
          </button>
        ) : (
          <div className="space-y-5">
            <div className="flex items-start justify-between gap-3">
              <div className="flex items-start gap-3.5 min-w-0">
                <div className="w-11 h-11 bg-zinc-900 border border-zinc-800 flex items-center justify-center shrink-0">
                  <Music size={18} className="text-white" />
                </div>
                <div className="min-w-0">
                  <p
                    className="font-semibold text-base text-white truncate"
                    title={slot.file!.name}
                  >
                    {slot.file!.name}
                  </p>
                  <div className="flex flex-wrap items-center gap-3 mt-1 text-xs font-mono text-zinc-400">
                    <span>{formatBytes(slot.file!.size)}</span>
                    {slot.song?.duration && (
                      <span>{formatDuration(slot.song.duration)}</span>
                    )}
                    {slot.analysis?.bpm && (
                      <span className="text-white font-semibold">
                        {slot.analysis.bpm.toFixed(1)} BPM
                      </span>
                    )}
                  </div>
                </div>
              </div>

              <button
                type="button"
                onClick={handleClearTrack}
                title="Eject Track"
                className="p-1.5 text-zinc-500 hover:text-white border border-transparent hover:border-zinc-800 transition-colors cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <div className="flex items-center justify-between pt-3 border-t border-zinc-800/80">
              <button
                type="button"
                onClick={handlePlayPause}
                className="inline-flex items-center gap-2 px-3.5 py-2 text-xs font-mono uppercase tracking-wider bg-zinc-900 hover:bg-zinc-800 text-zinc-200 border border-zinc-700 transition-colors cursor-pointer"
              >
                {playing ? <Pause size={13} /> : <Play size={13} />}
                {playing ? "Pause" : "Audition"}
              </button>

              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="text-xs font-mono text-zinc-500 hover:text-zinc-300 underline underline-offset-4 cursor-pointer"
              >
                Replace
              </button>
            </div>
          </div>
        )}

        {error && (
          <div className="mt-4 flex items-center gap-2 text-zinc-200 bg-zinc-900 border border-zinc-700 px-3.5 py-2.5 text-xs font-mono">
            <AlertCircle size={14} className="text-white shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </div>
    </div>
  );
}

export default function Studio() {
  const navigate = useNavigate();
  const { slots, setSlot, addSlot, removeSlot, user } = useSession();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState<string>("");
  const bulkInputRef = useRef<HTMLInputElement>(null);

  const loadedSlots = slots
    .map((s, i) => ({ ...s, index: i }))
    .filter((s) => s.file !== null);

  const canAnalyze = loadedSlots.length >= 2;

  const handleBulkFiles = (fileList: FileList | null) => {
    if (!fileList || fileList.length === 0) return;
    setError(null);

    const validFiles = Array.from(fileList)
      .filter((f) => {
        const ext = "." + f.name.split(".").pop()?.toLowerCase();
        return ALLOWED_EXT.includes(ext) && f.size <= MAX_MB * 1024 * 1024;
      })
      .slice(0, MAX_DECKS);

    if (validFiles.length === 0) {
      setError(`Select valid MP3 or WAV files under ${MAX_MB} MB.`);
      return;
    }

    // Fill empty slots first, then expand decks up to validFiles.length
    let fileCursor = 0;
    for (let i = 0; i < slots.length && fileCursor < validFiles.length; i++) {
      if (!slots[i].file) {
        setSlot(i, {
          file: validFiles[fileCursor],
          song: null,
          analysis: null,
        });
        fileCursor++;
      }
    }
    let nextIdx = slots.length;
    while (fileCursor < validFiles.length && nextIdx < MAX_DECKS) {
      setSlot(nextIdx, {
        file: validFiles[fileCursor],
        song: null,
        analysis: null,
      });
      fileCursor++;
      nextIdx++;
    }
  };

  const handleAnalyze = async () => {
    if (!canAnalyze) return;
    setLoading(true);
    setError(null);
    try {
      const activeSlots = slots
        .map((s, i) => ({ ...s, index: i }))
        .filter((s) => s.file !== null);

      setProgress(`Uploading ${activeSlots.length} tracks...`);
      const files = activeSlots.map((s) => s.file!);
      const songs = await uploadSongs(files, user?.id);

      songs.forEach((song, uploadIdx) => {
        const slotIndex = activeSlots[uploadIdx].index;
        setSlot(slotIndex, { song });
      });

      for (let i = 0; i < songs.length; i++) {
        const slotIndex = activeSlots[i].index;
        setProgress(`Analyzing track ${i + 1} of ${songs.length}...`);
        const analysis = await analyzeSong(songs[i].id);
        setSlot(slotIndex, { analysis });
      }

      setProgress("");
      navigate("/analysis");
    } catch (e: unknown) {
      const msg =
        (e as { response?: { data?: { detail?: string } }; message?: string })
          ?.response?.data?.detail ||
        (e as Error)?.message ||
        "Upload failed";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#09090b] text-[#fafafa]">
      {/* Page Header Bar */}
      <div className="w-full border-b border-zinc-800/90 px-6 sm:px-10 lg:px-16 py-10 lg:py-12">
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
          <div>
            <p className="text-xs font-mono uppercase tracking-[0.2em] text-zinc-500 mb-2">
              STAGE 01 // TRACK INGESTION
            </p>
            <h1 className="text-4xl sm:text-5xl font-bold text-white">
              Deck Studio
            </h1>
            <p className="text-zinc-400 text-base sm:text-lg mt-2">
              Load 2 or more tracks into the console. Add extra decks for
              extended multi-track sets.
            </p>
          </div>

          {/* Bulk Upload & Add Deck Controls */}
          <div className="flex flex-wrap items-center gap-3">
            <input
              ref={bulkInputRef}
              type="file"
              multiple
              accept=".mp3,.wav,audio/mpeg,audio/wav,audio/*"
              className="hidden"
              onChange={(e) => {
                handleBulkFiles(e.target.files);
                e.target.value = "";
              }}
            />
            <button
              type="button"
              onClick={() => bulkInputRef.current?.click()}
              className="inline-flex items-center gap-2 px-4 py-2.5 bg-zinc-900 hover:bg-zinc-800 text-zinc-200 border border-zinc-700 text-sm font-medium transition-colors cursor-pointer"
            >
              <FolderUp size={16} />
              Batch Load Files
            </button>

            {slots.length < MAX_DECKS && (
              <button
                type="button"
                onClick={addSlot}
                className="inline-flex items-center gap-2 px-4 py-2.5 bg-white text-black hover:bg-zinc-200 text-sm font-semibold transition-colors cursor-pointer"
              >
                <Plus size={16} />
                Add Deck ({slots.length + 1})
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Full-Width Responsive Deck Grid */}
      <div className="w-full px-6 sm:px-10 lg:px-16 py-10">
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {slots.map((_, i) => (
            <DeckCard
              key={i}
              index={i}
              canRemoveDeck={slots.length > 2}
              onRemoveDeck={() => removeSlot(i)}
            />
          ))}
        </div>

        {/* Status / Error Messages */}
        {error && (
          <div className="mt-8 flex items-center gap-3 text-white bg-zinc-900 border border-zinc-700 px-5 py-4 text-sm">
            <AlertCircle size={18} className="shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {loading && progress && (
          <div className="mt-8 flex items-center gap-3 text-white bg-zinc-900 border border-zinc-700 px-5 py-4 text-sm font-mono">
            <Loader2 size={18} className="animate-spin shrink-0" />
            <span>{progress}</span>
          </div>
        )}

        {/* Bottom Action Strip */}
        <div className="mt-10 pt-8 border-t border-zinc-800/90 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="text-sm font-mono text-zinc-400">
            ACTIVE DECKS:{" "}
            <span className="text-white font-semibold">
              {loadedSlots.length} / {slots.length}
            </span>{" "}
            <span className="text-zinc-600">(MINIMUM 2 REQUIRED)</span>
          </div>

          <button
            type="button"
            onClick={handleAnalyze}
            disabled={!canAnalyze || loading}
            className="inline-flex items-center justify-center gap-3 px-8 py-4 bg-white text-black hover:bg-zinc-200 disabled:bg-zinc-900 disabled:text-zinc-600 disabled:border disabled:border-zinc-800 font-semibold text-base transition-all cursor-pointer disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Processing Signal...
              </>
            ) : (
              <>
                Analyze {loadedSlots.length} Track
                {loadedSlots.length !== 1 ? "s" : ""}
                <ArrowRight size={18} />
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
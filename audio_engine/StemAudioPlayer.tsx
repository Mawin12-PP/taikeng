import React, { useState, useEffect, useRef } from 'react';
import { TriviaAudioEngine, StemMode, DistortMode } from './stem_audio_engine';

interface StemAudioPlayerProps {
  previewUrl: string;
  songTitle: string;
  artist: string;
  coverUrl?: string;
  onSnippetEnd?: () => void;
}

/**
 * 100% Free Client-Side DSP Player for:
 *   - Mode 1: Audio Snippet (Heardle / Random Drop)
 *   - Mode 2: Distorted Playback (Speed 1.5x / Slow 0.65x / Reverse)
 *   - Mode 9: Stem Isolation (Bass, Vocals, Drums/Cymbals)
 */
export const StemAudioPlayer: React.FC<StemAudioPlayerProps> = ({
  previewUrl,
  songTitle,
  artist,
  coverUrl,
}) => {
  const [engine] = useState(() => new TriviaAudioEngine());
  const [isPlaying, setIsPlaying] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [stem, setStem] = useState<StemMode>('full');
  const [distort, setDistort] = useState<DistortMode>('normal');
  const [heardleStep, setHeardleStep] = useState<number>(1); // 1s, 2s, 4s, 7s, 11s, 16s

  useEffect(() => {
    let isCancelled = false;
    setIsLoading(true);

    engine.loadTrack(previewUrl)
      .then(() => {
        if (!isCancelled) setIsLoading(false);
      })
      .catch((err) => {
        console.error('Audio load error:', err);
        if (!isCancelled) setIsLoading(false);
      });

    return () => {
      isCancelled = true;
      engine.stop();
    };
  }, [previewUrl, engine]);

  const handlePlayFull = () => {
    engine.play(stem, distort, 0);
    setIsPlaying(true);
  };

  const handlePlayHeardle = (seconds: number) => {
    engine.playHeardleStep(seconds);
    setIsPlaying(true);
  };

  const handlePlayRandomDrop = () => {
    engine.playRandomDrop(3.5);
    setIsPlaying(true);
  };

  const handleStop = () => {
    engine.stop();
    setIsPlaying(false);
  };

  const switchStem = (newStem: StemMode) => {
    setStem(newStem);
    if (isPlaying) {
      engine.play(newStem, distort, 0);
    }
  };

  const switchDistort = (newDistort: DistortMode) => {
    setDistort(newDistort);
    if (isPlaying) {
      engine.play(stem, newDistort, 0);
    }
  };

  return (
    <div className="bg-slate-900 text-white rounded-2xl p-6 shadow-xl max-w-md mx-auto border border-slate-800">
      {/* Header / Info */}
      <div className="flex items-center space-x-4 mb-6">
        {coverUrl && (
          <img
            src={coverUrl}
            alt={songTitle}
            className="w-16 h-16 rounded-lg object-cover shadow-md border border-slate-700"
          />
        )}
        <div className="overflow-hidden">
          <h3 className="text-lg font-bold truncate text-emerald-400">{songTitle}</h3>
          <p className="text-sm text-slate-400 truncate">{artist}</p>
        </div>
      </div>

      {/* Mode 9: Stem Track Controls */}
      <div className="mb-5">
        <label className="text-xs uppercase font-bold text-slate-400 tracking-wider block mb-2">
          Mode 9: Stem Track (แยกไลน์เสียงฟรี 100%)
        </label>
        <div className="grid grid-cols-4 gap-2">
          {[
            { id: 'full', label: 'Full Mix' },
            { id: 'bass', label: '🎸 เบส / Kick' },
            { id: 'vocals', label: '🎤 เสียงร้อง' },
            { id: 'drums', label: '🥁 กลอง / แฉ' },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => switchStem(item.id as StemMode)}
              className={`py-2 px-1 text-xs rounded-lg font-semibold transition ${
                stem === item.id
                  ? 'bg-emerald-500 text-slate-950 shadow-md'
                  : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      {/* Mode 2: Distorted Playback Controls */}
      <div className="mb-5">
        <label className="text-xs uppercase font-bold text-slate-400 tracking-wider block mb-2">
          Mode 2: เสียงดัดแปลง (Distorted)
        </label>
        <div className="grid grid-cols-4 gap-2">
          {[
            { id: 'normal', label: 'ปกติ (1.0x)' },
            { id: 'speed_up', label: 'เร็ว (1.5x)' },
            { id: 'slow_down', label: 'ยืดช้า (0.65x)' },
            { id: 'reverse', label: '⏪ ย้อนกลับ' },
          ].map((item) => (
            <button
              key={item.id}
              onClick={() => switchDistort(item.id as DistortMode)}
              className={`py-2 px-1 text-xs rounded-lg font-semibold transition ${
                distort === item.id
                  ? 'bg-indigo-500 text-white shadow-md'
                  : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      {/* Mode 1: Audio Snippet (Heardle / Random Drop) */}
      <div className="mb-6">
        <label className="text-xs uppercase font-bold text-slate-400 tracking-wider block mb-2">
          Mode 1: Audio Snippet
        </label>
        <div className="flex space-x-2">
          <button
            onClick={() => handlePlayHeardle(heardleStep)}
            disabled={isLoading}
            className="flex-1 py-2 px-3 text-xs bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold rounded-lg transition"
          >
            🎧 Heardle ({heardleStep}s)
          </button>
          <button
            onClick={() => handlePlayRandomDrop()}
            disabled={isLoading}
            className="flex-1 py-2 px-3 text-xs bg-fuchsia-600 hover:bg-fuchsia-500 text-white font-bold rounded-lg transition"
          >
            🎲 Random Drop (3.5s)
          </button>
        </div>
      </div>

      {/* Main Playback Bar */}
      <div className="flex space-x-3">
        {!isPlaying ? (
          <button
            onClick={handlePlayFull}
            disabled={isLoading}
            className="w-full py-3 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold rounded-xl shadow-lg transition flex justify-center items-center space-x-2"
          >
            <span>▶️ เล่นเสียง ({stem.toUpperCase()})</span>
          </button>
        ) : (
          <button
            onClick={handleStop}
            className="w-full py-3 bg-rose-600 hover:bg-rose-500 text-white font-bold rounded-xl shadow-lg transition flex justify-center items-center space-x-2"
          >
            <span>⏹️ หยุดเล่น</span>
          </button>
        )}
      </div>
    </div>
  );
};

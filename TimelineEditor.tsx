import { useState } from 'react';

interface GenerationTask {
  taskId: string;
  status: string;
  progress: number;
  videoUrl?: string;
}

interface TimelineEditorProps {
  task: GenerationTask | null;
  duration: number;
  fps: number;
}

export default function TimelineEditor({ task, duration, fps }: TimelineEditorProps) {
  const [currentFrame, setCurrentFrame] = useState(0);
  const [zoom, setZoom] = useState(1);

  const totalFrames = duration * fps;
  const frameWidth = 4 * zoom;
  const visibleFrames = Math.floor(800 / frameWidth);

  const handleTimelineClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const frame = Math.floor((x / rect.width) * totalFrames);
    setCurrentFrame(Math.max(0, Math.min(frame, totalFrames - 1)));
  };

  const formatTime = (frame: number) => {
    const seconds = Math.floor(frame / fps);
    const ms = Math.floor((frame % fps) / fps * 100);
    return `${seconds.toString().padStart(2, '0')}:${ms.toString().padStart(2, '0')}`;
  };

  return (
    <div className="glass-panel p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-medium text-dark-200 flex items-center gap-2">
          <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
          Timeline
        </h3>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1">
            <button
              onClick={() => setZoom(z => Math.max(0.5, z - 0.25))}
              className="p-1 text-dark-400 hover:text-dark-300"
            >
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 12H4" />
              </svg>
            </button>
            <span className="text-[10px] text-dark-500 w-6 text-center">{zoom}x</span>
            <button
              onClick={() => setZoom(z => Math.min(4, z + 0.25))}
              className="p-1 text-dark-400 hover:text-dark-300"
            >
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
              </svg>
            </button>
          </div>
          <span className="text-[11px] text-dark-500 font-mono">
            {formatTime(currentFrame)} / {formatTime(totalFrames)}
          </span>
        </div>
      </div>

      {/* Timeline Track */}
      <div
        className="relative h-16 bg-dark-900/50 rounded-lg overflow-hidden cursor-pointer border border-dark-600/20"
        onClick={handleTimelineClick}
      >
        {/* Frame indicators */}
        <div className="absolute inset-0 flex items-end">
          {Array.from({ length: Math.min(visibleFrames, 60) }).map((_, i) => (
            <div
              key={i}
              className="flex-1 h-full border-r border-dark-600/10 flex items-end"
              style={{ opacity: i % 5 === 0 ? 1 : 0.3 }}
            >
              {i % 5 === 0 && (
                <span className="text-[8px] text-dark-500 pb-0.5 px-0.5">
                  {Math.floor(i * (totalFrames / visibleFrames) / fps)}s
                </span>
              )}
            </div>
          ))}
        </div>

        {/* Playhead */}
        <div
          className="absolute top-0 bottom-0 w-0.5 bg-accent-400 shadow-sm shadow-accent-500/50 z-10 transition-all duration-100"
          style={{ left: `${(currentFrame / Math.max(totalFrames - 1, 1)) * 100}%` }}
        >
          <div className="w-3 h-3 bg-accent-400 rounded-full -ml-[5px] -mt-0.5 shadow-lg shadow-accent-500/50" />
        </div>

        {/* Filled progress */}
        <div
          className="absolute inset-y-0 left-0 bg-accent-500/10 border-r border-accent-500/30"
          style={{ width: `${(currentFrame / Math.max(totalFrames - 1, 1)) * 100}%` }}
        />

        {/* Keyframe markers (placeholder) */}
        <div className="absolute top-2 left-[20%] w-2 h-2 rounded-full bg-amber-400/60" />
        <div className="absolute top-2 left-[45%] w-2 h-2 rounded-full bg-emerald-400/60" />
        <div className="absolute top-2 left-[70%] w-2 h-2 rounded-full bg-amber-400/60" />
      </div>

      {/* Timeline info */}
      <div className="flex items-center justify-between mt-3">
        <div className="flex items-center gap-3 text-[10px] text-dark-500">
          <span>{duration}s duration</span>
          <span>•</span>
          <span>{fps} fps</span>
          <span>•</span>
          <span>{totalFrames} frames</span>
        </div>
        <div className="flex items-center gap-1">
          <span className="text-[10px] text-dark-500">Frame {currentFrame + 1}</span>
        </div>
      </div>
    </div>
  );
}

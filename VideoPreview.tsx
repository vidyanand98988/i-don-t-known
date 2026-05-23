import { useState, useEffect, useRef } from 'react';

interface GenerationTask {
  taskId: string;
  status: string;
  progress: number;
  videoUrl?: string;
}

interface VideoPreviewProps {
  task: GenerationTask | null;
  error: string | null;
}

export default function VideoPreview({ task, error }: VideoPreviewProps) {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);

  useEffect(() => {
    if (task?.videoUrl && videoRef.current) {
      videoRef.current.load();
    }
  }, [task?.videoUrl]);

  const getStatusDisplay = () => {
    if (error) return { icon: '⚠️', text: error, color: 'text-red-400' };
    if (!task) return { icon: '🎬', text: 'Ready to generate', color: 'text-dark-400' };
    switch (task.status) {
      case 'queued':
        return { icon: '⏳', text: 'Queued...', color: 'text-amber-400' };
      case 'analyzing_prompt':
        return { icon: '🤖', text: 'Analyzing prompt...', color: 'text-sky-400' };
      case 'generating_keyframes':
        return { icon: '🎨', text: 'Generating keyframes...', color: 'text-accent-400' };
      case 'applying_temporal_consistency':
        return { icon: '🔄', text: 'Ensuring temporal consistency...', color: 'text-purple-400' };
      case 'predicting_motion':
        return { icon: '🏃', text: 'Predicting motion...', color: 'text-emerald-400' };
      case 'applying_camera_controls':
        return { icon: '📷', text: 'Applying camera controls...', color: 'text-pink-400' };
      case 'upscaling':
        return { icon: '🔍', text: 'Upscaling to 4K...', color: 'text-amber-400' };
      case 'generating_audio':
        return { icon: '🎵', text: 'Generating audio...', color: 'text-indigo-400' };
      case 'syncing_lips':
        return { icon: '👄', text: 'Syncing lips...', color: 'text-rose-400' };
      case 'exporting':
        return { icon: '📦', text: 'Exporting video...', color: 'text-teal-400' };
      case 'completed':
        return { icon: '✅', text: 'Generation complete!', color: 'text-emerald-400' };
      case 'failed':
        return { icon: '❌', text: 'Generation failed', color: 'text-red-400' };
      default:
        return { icon: '⏳', text: task.status, color: 'text-dark-400' };
    }
  };

  const status = getStatusDisplay();

  return (
    <div className="glass-panel overflow-hidden">
      {/* Preview Header */}
      <div className="px-5 py-3 border-b border-dark-600/30 flex items-center justify-between">
        <h3 className="text-sm font-medium text-dark-200 flex items-center gap-2">
          <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
          </svg>
          Preview
        </h3>
        {task?.videoUrl && (
          <div className="flex items-center gap-2">
            <span className="text-xs text-dark-400">
              {(task.progress * 100).toFixed(0)}%
            </span>
          </div>
        )}
      </div>

      {/* Preview Area */}
      <div className="relative bg-dark-900/80">
        {task?.videoUrl ? (
          <video
            ref={videoRef}
            src={task.videoUrl}
            className="w-full aspect-video object-contain"
            controls
            autoPlay
            onPlay={() => setIsPlaying(true)}
            onPause={() => setIsPlaying(false)}
          />
        ) : (
          <div className="w-full aspect-video flex flex-col items-center justify-center gap-4">
            {/* Empty state animation */}
            <div className="relative">
              <div className="w-24 h-24 rounded-2xl bg-dark-800 border border-dark-600/50 flex items-center justify-center">
                <svg className="w-12 h-12 text-dark-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </div>
              <div className="absolute -top-1 -right-1 w-5 h-5 bg-accent-500 rounded-full flex items-center justify-center">
                <span className="text-[10px] text-white font-bold">AI</span>
              </div>
            </div>
            <p className={`text-sm ${status.color}`}>{status.text}</p>
            <p className="text-xs text-dark-500 max-w-xs text-center">
              Type a prompt and click generate to create your AI video
            </p>
          </div>
        )}

        {/* Progress overlay */}
        {task && task.status !== 'completed' && task.status !== 'failed' && (
          <div className="absolute bottom-0 left-0 right-0 p-4 bg-gradient-to-t from-dark-900/90">
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${Math.max(task.progress * 100, 5)}%` }}
              />
            </div>
            <div className="flex items-center justify-between mt-2">
              <span className={`text-xs ${status.color} flex items-center gap-1.5`}>
                <span className={`w-1.5 h-1.5 rounded-full ${task.status === 'queued' ? 'bg-amber-400 animate-pulse' : 'bg-accent-400'}`} />
                {status.text}
              </span>
              <span className="text-xs text-dark-500">
                {(task.progress * 100).toFixed(0)}%
              </span>
            </div>
          </div>
        )}

        {/* Error overlay */}
        {error && (
          <div className="absolute inset-0 flex items-center justify-center bg-dark-900/80 backdrop-blur-sm">
            <div className="text-center p-6">
              <div className="w-12 h-12 rounded-full bg-red-500/20 flex items-center justify-center mx-auto mb-3">
                <svg className="w-6 h-6 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
              </div>
              <p className="text-sm text-red-400">{error}</p>
            </div>
          </div>
        )}
      </div>

      {/* Video Info Bar */}
      {task?.videoUrl && (
        <div className="px-5 py-2.5 bg-dark-800/60 flex items-center gap-4 text-xs text-dark-400">
          <span className="flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
            Complete
          </span>
          <span>•</span>
          <span>{(task.progress * 100).toFixed(0)}% quality</span>
          <span>•</span>
          <span className="font-mono">{task.taskId.slice(0, 8)}...</span>
        </div>
      )}
    </div>
  );
}

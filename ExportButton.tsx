import { useState } from 'react';

interface GenerationTask {
  taskId: string;
  status: string;
  progress: number;
  videoUrl?: string;
}

interface ExportButtonProps {
  task: GenerationTask | null;
  fps: number;
  resolution: string;
}

const SOCIAL_PLATFORMS = [
  { id: 'youtube', label: 'YouTube', icon: '▶️', format: '16:9' },
  { id: 'tiktok', label: 'TikTok', icon: '🎵', format: '9:16' },
  { id: 'instagram_reel', label: 'IG Reel', icon: '📱', format: '9:16' },
  { id: 'instagram_post', label: 'IG Post', icon: '📸', format: '1:1' },
  { id: 'twitter', label: 'X/Twitter', icon: '🐦', format: '16:9' },
  { id: 'linkedin', label: 'LinkedIn', icon: '💼', format: '16:9' },
  { id: 'facebook', label: 'Facebook', icon: '👍', format: '16:9' },
];

export default function ExportButton({ task, fps, resolution }: ExportButtonProps) {
  const [showOptions, setShowOptions] = useState(false);
  const [selectedFormat, setSelectedFormat] = useState('mp4');
  const [exporting, setExporting] = useState(false);
  const [selectedPlatform, setSelectedPlatform] = useState<string | null>(null);

  const isComplete = task?.status === 'completed';

  const handleExport = async () => {
    setExporting(true);
    setSelectedPlatform(null);
    await new Promise(r => setTimeout(r, 1500));
    setExporting(false);
  };

  const handleSocialExport = async (platform: string) => {
    setExporting(true);
    setSelectedPlatform(platform);
    await new Promise(r => setTimeout(r, 2000));
    setExporting(false);
    setSelectedPlatform(null);
  };

  return (
    <div className="glass-panel p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-medium text-dark-200 flex items-center gap-2">
          <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          Export
        </h3>
        <div className="text-[10px] text-dark-500 font-mono">
          {resolution} · {fps}fps
        </div>
      </div>

      {/* Format selector */}
      <div className="flex gap-2 mb-4">
        {['mp4', 'webm', 'gif'].map((fmt) => (
          <button
            key={fmt}
            onClick={() => setSelectedFormat(fmt)}
            className={`chip uppercase ${selectedFormat === fmt ? 'chip-active' : ''}`}
          >
            {fmt}
          </button>
        ))}
      </div>

      {/* Main export button */}
      <button
        onClick={handleExport}
        disabled={!isComplete || exporting}
        className="btn-primary w-full flex items-center justify-center gap-2"
      >
        {exporting && !selectedPlatform ? (
          <>
            <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
            Exporting...
          </>
        ) : (
          <>
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Export {selectedFormat.toUpperCase()}
          </>
        )}
      </button>

      {/* Social export */}
      {isComplete && (
        <div className="mt-4 pt-4 border-t border-dark-600/20">
          <p className="text-[10px] text-dark-500 mb-3">Export for social media</p>
          <div className="grid grid-cols-7 gap-1.5">
            {SOCIAL_PLATFORMS.map((platform) => (
              <button
                key={platform.id}
                onClick={() => handleSocialExport(platform.id)}
                disabled={exporting}
                className="flex flex-col items-center gap-1 p-2 rounded-lg bg-dark-800/40 border border-dark-600/20
                           hover:border-dark-500/40 hover:bg-dark-700/40 transition-all duration-200
                           disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <span className="text-base">{platform.icon}</span>
                <span className="text-[8px] text-dark-500">{platform.format}</span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

interface AudioControlsProps {
  audioType: string | null;
  musicStyle: string;
  lipSync: boolean;
  onAudioTypeChange: (type: string | null) => void;
  onMusicStyleChange: (style: string) => void;
  onLipSyncChange: (val: boolean) => void;
}

const MUSIC_STYLES = [
  { id: 'epic', label: 'Epic', icon: '🎺' },
  { id: 'romantic', label: 'Romantic', icon: '💕' },
  { id: 'suspense', label: 'Suspense', icon: '🔪' },
  { id: 'happy', label: 'Happy', icon: '😄' },
  { id: 'sad', label: 'Sad', icon: '😢' },
  { id: 'action', label: 'Action', icon: '💥' },
  { id: 'mysterious', label: 'Mysterious', icon: '🔮' },
  { id: 'calm', label: 'Calm', icon: '🧘' },
  { id: 'jazz', label: 'Jazz', icon: '🎷' },
  { id: 'electronic', label: 'Electronic', icon: '🎛️' },
];

export default function AudioControls({
  audioType, musicStyle, lipSync,
  onAudioTypeChange, onMusicStyleChange, onLipSyncChange,
}: AudioControlsProps) {
  return (
    <div className="glass-panel p-5 space-y-5 animate-in">
      {/* Audio Type */}
      <div>
        <h4 className="text-xs font-semibold text-dark-300 uppercase tracking-wider mb-3">Audio Type</h4>
        <div className="flex gap-2">
          {[
            { id: null, label: 'None', icon: '🔇' },
            { id: 'music', label: 'Background Music', icon: '🎵' },
            { id: 'sound_effect', label: 'Sound Effects', icon: '🔊' },
          ].map((opt) => (
            <button
              key={opt.id || 'none'}
              onClick={() => onAudioTypeChange(opt.id)}
              className={`chip ${audioType === opt.id ? 'chip-active' : ''}`}
            >
              {opt.icon} {opt.label}
            </button>
          ))}
        </div>
      </div>

      {/* Music Style Selector */}
      {audioType === 'music' && (
        <div>
          <h4 className="text-xs font-semibold text-dark-300 uppercase tracking-wider mb-3">Music Style</h4>
          <div className="flex flex-wrap gap-1.5">
            {MUSIC_STYLES.map((style) => (
              <button
                key={style.id}
                onClick={() => onMusicStyleChange(style.id)}
                className={`chip ${musicStyle === style.id ? 'chip-active' : ''}`}
              >
                {style.icon} {style.label}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Lip Sync */}
      <label className="flex items-center gap-3 p-3 rounded-lg bg-dark-800/40 border border-dark-600/20
                        hover:border-dark-500/30 cursor-pointer transition-all duration-200">
        <div className={`
          w-9 h-9 rounded-lg flex items-center justify-center text-base
          ${lipSync ? 'bg-accent-500/20 border border-accent-500/30' : 'bg-dark-700/50 border border-dark-600/30'}
        `}>
          👄
        </div>
        <div className="flex-1">
          <div className="text-xs font-medium text-dark-200">Lip Sync</div>
          <div className="text-[10px] text-dark-500">Synchronize mouth movements with audio</div>
        </div>
        <div className={`
          w-8 h-5 rounded-full transition-colors duration-200 relative
          ${lipSync ? 'bg-accent-500' : 'bg-dark-600'}
        `}>
          <input
            type="checkbox"
            checked={lipSync}
            onChange={(e) => onLipSyncChange(e.target.checked)}
            className="sr-only"
          />
          <div className={`
            absolute top-0.5 w-4 h-4 rounded-full bg-white transition-all duration-200 shadow-sm
            ${lipSync ? 'left-[18px]' : 'left-0.5'}
          `} />
        </div>
      </label>
    </div>
  );
}

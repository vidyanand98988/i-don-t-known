interface SettingsPanelProps {
  fps: number;
  resolution: string;
  duration: number;
  lighting: string;
  mood: string;
  slowMotion: boolean;
  depthSimulation: boolean;
  objectTracking: boolean;
  onFpsChange: (fps: number) => void;
  onResolutionChange: (res: string) => void;
  onDurationChange: (dur: number) => void;
  onLightingChange: (lighting: string) => void;
  onMoodChange: (mood: string) => void;
  onSlowMotionChange: (val: boolean) => void;
  onDepthSimulationChange: (val: boolean) => void;
  onObjectTrackingChange: (val: boolean) => void;
}

const LIGHTING_OPTIONS = [
  { id: 'golden_hour', label: 'Golden Hour', icon: '🌅' },
  { id: 'blue_hour', label: 'Blue Hour', icon: '🌆' },
  { id: 'dramatic', label: 'Dramatic', icon: '🎭' },
  { id: 'soft', label: 'Soft', icon: '☁️' },
  { id: 'neon', label: 'Neon', icon: '💡' },
  { id: 'candlelight', label: 'Candlelight', icon: '🕯️' },
  { id: 'studio', label: 'Studio', icon: '🎬' },
  { id: 'natural', label: 'Natural', icon: '☀️' },
  { id: 'moody', label: 'Moody', icon: '🌑' },
  { id: 'backlit', label: 'Backlit', icon: '✨' },
];

const MOOD_OPTIONS = [
  { id: 'joy', label: 'Joy', icon: '😊' },
  { id: 'sadness', label: 'Sadness', icon: '😢' },
  { id: 'anger', label: 'Anger', icon: '😠' },
  { id: 'fear', label: 'Fear', icon: '😨' },
  { id: 'surprise', label: 'Surprise', icon: '😮' },
  { id: 'neutral', label: 'Neutral', icon: '😐' },
  { id: 'love', label: 'Love', icon: '🥰' },
  { id: 'excitement', label: 'Excitement', icon: '🤩' },
  { id: 'mystery', label: 'Mystery', icon: '🤔' },
];

export default function SettingsPanel({
  fps, resolution, duration, lighting, mood,
  slowMotion, depthSimulation, objectTracking,
  onFpsChange, onResolutionChange, onDurationChange,
  onLightingChange, onMoodChange,
  onSlowMotionChange, onDepthSimulationChange, onObjectTrackingChange,
}: SettingsPanelProps) {
  return (
    <div className="glass-panel p-5 space-y-6 animate-in">
      {/* Video Settings */}
      <div>
        <h4 className="text-xs font-semibold text-dark-300 uppercase tracking-wider mb-3">Video Settings</h4>
        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="block text-[11px] text-dark-400 mb-1.5">FPS</label>
            <div className="flex gap-1">
              {[24, 30, 60].map((f) => (
                <button
                  key={f}
                  onClick={() => onFpsChange(f)}
                  className={`chip flex-1 text-center ${fps === f ? 'chip-active' : ''}`}
                >
                  {f}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-[11px] text-dark-400 mb-1.5">Resolution</label>
            <select
              value={resolution}
              onChange={(e) => onResolutionChange(e.target.value)}
              className="select-field text-xs py-2"
            >
              <option value="720p">720p</option>
              <option value="1080p">1080p</option>
              <option value="1440p">1440p</option>
              <option value="2160p">4K</option>
            </select>
          </div>

          <div>
            <label className="block text-[11px] text-dark-400 mb-1.5">Duration</label>
            <div className="flex items-center gap-2">
              <input
                type="range"
                min="2"
                max="30"
                step="1"
                value={duration}
                onChange={(e) => onDurationChange(Number(e.target.value))}
                className="flex-1 accent-accent-500"
              />
              <span className="text-xs text-dark-300 w-8 text-right font-mono">{duration}s</span>
            </div>
          </div>
        </div>
      </div>

      {/* Lighting */}
      <div>
        <h4 className="text-xs font-semibold text-dark-300 uppercase tracking-wider mb-3">Lighting</h4>
        <div className="flex flex-wrap gap-1.5">
          {LIGHTING_OPTIONS.map((opt) => (
            <button
              key={opt.id}
              onClick={() => onLightingChange(opt.id)}
              className={`chip ${lighting === opt.id ? 'chip-active' : ''}`}
            >
              {opt.icon} {opt.label}
            </button>
          ))}
        </div>
      </div>

      {/* Mood */}
      <div>
        <h4 className="text-xs font-semibold text-dark-300 uppercase tracking-wider mb-3">Mood / Emotion</h4>
        <div className="flex flex-wrap gap-1.5">
          {MOOD_OPTIONS.map((opt) => (
            <button
              key={opt.id}
              onClick={() => onMoodChange(opt.id)}
              className={`chip ${mood === opt.id ? 'chip-active' : ''}`}
            >
              {opt.icon} {opt.label}
            </button>
          ))}
        </div>
      </div>

      {/* Advanced Features */}
      <div>
        <h4 className="text-xs font-semibold text-dark-300 uppercase tracking-wider mb-3">Advanced</h4>
        <div className="space-y-2.5">
          {[
            { id: 'slowMotion', label: 'Slow Motion', desc: 'Add smooth slow-motion effect', icon: '🐢', checked: slowMotion, onChange: onSlowMotionChange },
            { id: 'depth', label: 'Depth Simulation', desc: 'Simulate depth of field and 3D parallax', icon: '🔲', checked: depthSimulation, onChange: onDepthSimulationChange },
            { id: 'tracking', label: 'Object Tracking', desc: 'Track and follow objects in scene', icon: '🎯', checked: objectTracking, onChange: onObjectTrackingChange },
          ].map((feature) => (
            <label
              key={feature.id}
              className="flex items-center gap-3 p-2.5 rounded-lg bg-dark-800/40 border border-dark-600/20
                         hover:border-dark-500/30 cursor-pointer transition-all duration-200"
            >
              <div className={`
                w-9 h-9 rounded-lg flex items-center justify-center text-base
                ${feature.checked ? 'bg-accent-500/20 border border-accent-500/30' : 'bg-dark-700/50 border border-dark-600/30'}
              `}>
                {feature.icon}
              </div>
              <div className="flex-1 min-w-0">
                <div className="text-xs font-medium text-dark-200">{feature.label}</div>
                <div className="text-[10px] text-dark-500 truncate">{feature.desc}</div>
              </div>
              <div className={`
                w-8 h-5 rounded-full transition-colors duration-200 relative
                ${feature.checked ? 'bg-accent-500' : 'bg-dark-600'}
              `}>
                <input
                  type="checkbox"
                  checked={feature.checked}
                  onChange={(e) => feature.onChange(e.target.checked)}
                  className="sr-only"
                />
                <div className={`
                  absolute top-0.5 w-4 h-4 rounded-full bg-white transition-all duration-200 shadow-sm
                  ${feature.checked ? 'left-[18px]' : 'left-0.5'}
                `} />
              </div>
            </label>
          ))}
        </div>
      </div>
    </div>
  );
}

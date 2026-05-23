import { useState, useRef, useEffect } from 'react';
import axios from 'axios';

type GenerationStatus = 'idle' | 'generating' | 'completed' | 'error';

interface ViralTask {
  taskId: string;
  status: string;
  progress: number;
  videoUrl?: string;
  style?: string;
  caption_data?: any;
}

const VIRAL_STYLES = [
  { id: 'luxury_ad', label: 'Luxury Ad', icon: '💎', desc: 'Premium high-end product showcases', gradient: 'from-amber-500/20 to-yellow-500/20' },
  { id: 'perfume_commercial', label: 'Perfume', icon: '🌹', desc: 'Sensual, dreamy fragrance ads', gradient: 'from-pink-500/20 to-rose-500/20' },
  { id: 'tech_product_ad', label: 'Tech Ad', icon: '⚡', desc: 'Sleek futuristic product reveals', gradient: 'from-cyan-500/20 to-blue-500/20' },
  { id: 'fashion_reel', label: 'Fashion', icon: '👗', desc: 'Runway-style fashion edits', gradient: 'from-purple-500/20 to-fuchsia-500/20' },
  { id: 'anime_edit', label: 'Anime', icon: '🎌', desc: 'Vibrant anime-style edits', gradient: 'from-pink-500/20 to-violet-500/20' },
  { id: 'motivational_edit', label: 'Motivational', icon: '🔥', desc: 'Inspirational journey edits', gradient: 'from-orange-500/20 to-red-500/20' },
];

const CAPTION_STYLES = [
  { id: 'trending', label: 'Trending', desc: 'Bold, word-by-word captions' },
  { id: 'minimal', label: 'Minimal', desc: 'Clean, transparent style' },
  { id: 'cinematic', label: 'Cinematic', desc: 'Typewriter with background' },
  { id: 'bold', label: 'Bold', desc: 'Large, impactful text' },
];

export default function ViralStudio() {
  const [prompt, setPrompt] = useState('');
  const [selectedStyle, setSelectedStyle] = useState('luxury_ad');
  const [duration, setDuration] = useState(15);
  const [aspectRatio, setAspectRatio] = useState('9:16');
  const [captionStyle, setCaptionStyle] = useState('trending');
  const [hookEnabled, setHookEnabled] = useState(true);
  const [captionsEnabled, setCaptionsEnabled] = useState(true);
  const [beatSync, setBeatSync] = useState(true);
  const [fastCuts, setFastCuts] = useState(true);
  const [motionBlur, setMotionBlur] = useState(true);
  const [dynamicZoom, setDynamicZoom] = useState(true);
  const [productHighlight, setProductHighlight] = useState(false);
  const [currentTask, setCurrentTask] = useState<ViralTask | null>(null);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const statusInterval = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    return () => {
      if (statusInterval.current) clearInterval(statusInterval.current);
    };
  }, []);

  useEffect(() => {
    if (['luxury_ad', 'perfume_commercial', 'tech_product_ad'].includes(selectedStyle)) {
      setProductHighlight(true);
    }
  }, [selectedStyle]);

  const handleGenerate = async () => {
    if (!prompt.trim()) return;

    setError(null);
    setCurrentTask({ taskId: '', status: 'generating', progress: 0 });

    try {
      const response = await axios.post('/api/viral/generate', {
        prompt: prompt.trim(),
        style: selectedStyle,
        duration,
        aspect_ratio: aspectRatio,
        caption_style: captionStyle,
        hook_enabled: hookEnabled,
        captions_enabled: captionsEnabled,
        beat_sync: beatSync,
        fast_cuts: fastCuts,
        motion_blur: motionBlur,
        dynamic_zoom: dynamicZoom,
        product_highlight: productHighlight,
      });

      const { task_id } = response.data;
      const newTask: ViralTask = { taskId: task_id, status: 'queued', progress: 0, style: selectedStyle };
      setCurrentTask(newTask);

      statusInterval.current = setInterval(async () => {
        try {
          const statusResponse = await axios.get(`/api/viral/status/${task_id}`);
          const { status, progress, video_url, caption_data } = statusResponse.data;

          const updated: ViralTask = {
            taskId: task_id,
            status,
            progress,
            videoUrl: video_url,
            style: selectedStyle,
            caption_data,
          };
          setCurrentTask(updated);

          if (status === 'completed' || status === 'failed') {
            if (statusInterval.current) clearInterval(statusInterval.current);
          }
        } catch {
          if (statusInterval.current) clearInterval(statusInterval.current);
        }
      }, 1000);
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Generation failed');
      setCurrentTask(null);
    }
  };

  const getStatusDisplay = (status: string) => {
    const statusMap: Record<string, { icon: string; text: string; color: string }> = {
      queued: { icon: '⏳', text: 'Queued...', color: 'text-amber-400' },
      analyzing: { icon: '🤖', text: 'Analyzing prompt...', color: 'text-sky-400' },
      generating_hook: { icon: '🎣', text: 'Crafting hook...', color: 'text-accent-400' },
      generating_segments: { icon: '🎬', text: 'Generating segments...', color: 'text-purple-400' },
      applying_effects: { icon: '✨', text: 'Applying viral effects...', color: 'text-emerald-400' },
      syncing_beats: { icon: '🎵', text: 'Syncing to beat...', color: 'text-pink-400' },
      generating_captions: { icon: '💬', text: 'Adding captions...', color: 'text-indigo-400' },
      rendering: { icon: '🎞️', text: 'Rendering final video...', color: 'text-amber-400' },
      completed: { icon: '✅', text: 'Ready to go viral!', color: 'text-emerald-400' },
      failed: { icon: '❌', text: 'Generation failed', color: 'text-red-400' },
    };
    return statusMap[status] || { icon: '⏳', text: status, color: 'text-dark-400' };
  };

  const statusInfo = currentTask ? getStatusDisplay(currentTask.status) : null;

  return (
    <div className="min-h-screen">
      <div className="max-w-[1600px] mx-auto px-6 py-8 space-y-8">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold tracking-tight">
              <span className="text-gradient-accent">Viral</span>
              <span className="text-dark-200"> Studio</span>
            </h1>
            <p className="text-dark-400 mt-1 text-sm">
              AI-powered viral short-form videos for TikTok, Reels & YouTube Shorts
            </p>
          </div>
          <div className="flex items-center gap-3">
            <span className="text-xs text-dark-500 px-3 py-1.5 rounded-full bg-dark-800 border border-dark-600/30">
              {aspectRatio} · {duration}s · {selectedStyle.replace('_', ' ')}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
          {/* Left Column */}
          <div className="xl:col-span-7 space-y-6">
            {/* Prompt */}
            <div className="glass-panel p-6 glow-border">
              <div className="flex items-center justify-between mb-4">
                <label className="text-sm font-medium text-dark-200 flex items-center gap-2">
                  <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
                  </svg>
                  Describe Your Viral Video
                </label>
                <span className="text-xs text-dark-400">{prompt.length} characters</span>
              </div>
              <textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Describe your viral video concept... (e.g., 'A luxury perfume ad with golden light reflecting off crystal bottles, slow motion liquid splashes, elegant atmosphere')"
                className="w-full min-h-[120px] px-4 py-3 bg-dark-900/50 border border-dark-600/40
                           text-dark-100 rounded-xl resize-none
                           placeholder:text-dark-500 text-sm leading-relaxed
                           focus:outline-none focus:border-accent-500/40 focus:ring-1 focus:ring-accent-500/10
                           transition-all duration-200"
                disabled={currentTask?.status === 'generating' || currentTask?.status === 'queued'}
              />
              <div className="flex items-center justify-between mt-5 pt-4 border-t border-dark-600/30">
                <div className="flex items-center gap-2 text-xs text-dark-500">
                  <kbd className="px-1.5 py-0.5 bg-dark-700 rounded text-dark-400 font-mono text-[10px]">⌘</kbd>
                  <kbd className="px-1.5 py-0.5 bg-dark-700 rounded text-dark-400 font-mono text-[10px]">⏎</kbd>
                  <span>to generate</span>
                </div>
                <button
                  onClick={handleGenerate}
                  disabled={!prompt.trim() || (currentTask?.status === 'generating' || currentTask?.status === 'queued')}
                  className="btn-primary flex items-center gap-2"
                >
                  {(currentTask?.status === 'generating' || currentTask?.status === 'queued') ? (
                    <>
                      <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                      </svg>
                      Creating...
                    </>
                  ) : (
                    <>
                      <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                      Generate Viral Video
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Style Selector */}
            <div className="glass-panel p-5">
              <label className="text-sm font-medium text-dark-200 flex items-center gap-2 mb-4">
                <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                Viral Style
              </label>
              <div className="grid grid-cols-3 md:grid-cols-6 gap-3">
                {VIRAL_STYLES.map((style) => (
                  <button
                    key={style.id}
                    onClick={() => setSelectedStyle(style.id)}
                    className={`
                      relative flex flex-col items-center gap-2 p-4 rounded-xl
                      border transition-all duration-200
                      ${selectedStyle === style.id
                        ? 'border-accent-500/40 bg-gradient-to-br ' + style.gradient + ' shadow-sm'
                        : 'border-dark-600/30 hover:border-dark-500/50 bg-dark-800/40'
                      }
                    `}
                  >
                    <span className="text-2xl">{style.icon}</span>
                    <span className={`text-xs font-medium ${selectedStyle === style.id ? 'text-dark-100' : 'text-dark-400'}`}>
                      {style.label}
                    </span>
                    <span className="text-[9px] text-dark-500 text-center leading-tight">{style.desc}</span>
                    {selectedStyle === style.id && (
                      <div className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-accent-400" />
                    )}
                  </button>
                ))}
              </div>
            </div>

            {/* Caption Style */}
            <div className="glass-panel p-5">
              <div className="flex items-center justify-between mb-4">
                <label className="text-sm font-medium text-dark-200 flex items-center gap-2">
                  <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
                  </svg>
                  Caption Style
                </label>
                <label className="flex items-center gap-2 text-xs text-dark-400 cursor-pointer">
                  <div className={`w-8 h-4 rounded-full transition-colors relative ${captionsEnabled ? 'bg-accent-500' : 'bg-dark-600'}`}>
                    <input type="checkbox" checked={captionsEnabled} onChange={(e) => setCaptionsEnabled(e.target.checked)} className="sr-only" />
                    <div className={`absolute top-0.5 w-3 h-3 rounded-full bg-white transition-all ${captionsEnabled ? 'left-[18px]' : 'left-0.5'}`} />
                  </div>
                  AI Captions
                </label>
              </div>
              {captionsEnabled && (
                <div className="grid grid-cols-4 gap-2">
                  {CAPTION_STYLES.map((cs) => (
                    <button
                      key={cs.id}
                      onClick={() => setCaptionStyle(cs.id)}
                      className={`p-3 rounded-xl border text-center transition-all ${
                        captionStyle === cs.id
                          ? 'border-accent-500/40 bg-accent-500/10'
                          : 'border-dark-600/30 bg-dark-800/40 hover:border-dark-500/50'
                      }`}
                    >
                      <div className="text-xs font-medium text-dark-200 mb-1">{cs.label}</div>
                      <div className="text-[9px] text-dark-500">{cs.desc}</div>
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Advanced Settings */}
            <div className="glass-panel p-5">
              <button
                onClick={() => setShowAdvanced(!showAdvanced)}
                className="flex items-center justify-between w-full"
              >
                <h4 className="text-xs font-semibold text-dark-300 uppercase tracking-wider flex items-center gap-2">
                  <svg className={`w-3 h-3 transition-transform ${showAdvanced ? 'rotate-90' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                  </svg>
                  Viral Effects
                </h4>
                <span className="text-xs text-dark-500">{showAdvanced ? 'Hide' : 'Configure'}</span>
              </button>
              {showAdvanced && (
                <div className="mt-4 space-y-4">
                  {/* Duration & Aspect Ratio */}
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-[11px] text-dark-400 mb-1.5">Duration (seconds)</label>
                      <div className="flex items-center gap-2">
                        <input type="range" min="5" max="60" step="1" value={duration}
                          onChange={(e) => setDuration(Number(e.target.value))}
                          className="flex-1 accent-accent-500" />
                        <span className="text-xs text-dark-300 w-8 text-right font-mono">{duration}s</span>
                      </div>
                    </div>
                    <div>
                      <label className="block text-[11px] text-dark-400 mb-1.5">Aspect Ratio</label>
                      <div className="flex gap-1">
                        {['9:16', '1:1', '16:9'].map((ratio) => (
                          <button key={ratio} onClick={() => setAspectRatio(ratio)}
                            className={`chip flex-1 text-center text-xs ${aspectRatio === ratio ? 'chip-active' : ''}`}>
                            {ratio}
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Toggle switches */}
                  {[
                    { id: 'hookEnabled', label: 'Hook Generation', desc: 'AI-powered hook in first 3 seconds', icon: '🎣', checked: hookEnabled, onChange: setHookEnabled },
                    { id: 'beatSync', label: 'Beat Sync', desc: 'Sync cuts and effects to music beat', icon: '🎵', checked: beatSync, onChange: setBeatSync },
                    { id: 'fastCuts', label: 'Fast Cuts', desc: 'Rapid editing with dynamic pacing', icon: '✂️', checked: fastCuts, onChange: setFastCuts },
                    { id: 'motionBlur', label: 'Motion Blur', desc: 'Smooth blur on fast movements', icon: '💫', checked: motionBlur, onChange: setMotionBlur },
                    { id: 'dynamicZoom', label: 'Dynamic Zoom', desc: 'Auto zoom effects synced to content', icon: '🔍', checked: dynamicZoom, onChange: setDynamicZoom },
                    { id: 'productHighlight', label: 'Product Highlight', desc: 'Glow, sparkle, and emphasis effects', icon: '💎', checked: productHighlight, onChange: setProductHighlight },
                  ].map((feature) => (
                    <label key={feature.id} className="flex items-center gap-3 p-2.5 rounded-lg bg-dark-800/40 border border-dark-600/20 hover:border-dark-500/30 cursor-pointer transition-all">
                      <div className={`w-8 h-8 rounded-lg flex items-center justify-center text-sm ${feature.checked ? 'bg-accent-500/20 border border-accent-500/30' : 'bg-dark-700/50 border border-dark-600/30'}`}>
                        {feature.icon}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="text-xs font-medium text-dark-200">{feature.label}</div>
                        <div className="text-[10px] text-dark-500 truncate">{feature.desc}</div>
                      </div>
                      <div className={`w-8 h-5 rounded-full transition-colors relative ${feature.checked ? 'bg-accent-500' : 'bg-dark-600'}`}>
                        <input type="checkbox" checked={feature.checked} onChange={(e) => feature.onChange(e.target.checked)} className="sr-only" />
                        <div className={`absolute top-0.5 w-4 h-4 rounded-full bg-white transition-all shadow-sm ${feature.checked ? 'left-[18px]' : 'left-0.5'}`} />
                      </div>
                    </label>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Right Column */}
          <div className="xl:col-span-5 space-y-6">
            {/* Preview */}
            <div className="glass-panel overflow-hidden">
              <div className="px-5 py-3 border-b border-dark-600/30 flex items-center justify-between">
                <h3 className="text-sm font-medium text-dark-200 flex items-center gap-2">
                  <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                  </svg>
                  Preview {aspectRatio === '9:16' ? '(TikTok/Reels)' : aspectRatio === '1:1' ? '(IG Post)' : '(YouTube)'}
                </h3>
              </div>
              <div className="relative bg-dark-900/80 flex items-center justify-center" style={{ minHeight: '400px' }}>
                {currentTask?.videoUrl ? (
                  <video src={currentTask.videoUrl} className="w-full max-h-[600px] object-contain" controls autoPlay />
                ) : (
                  <div className="flex flex-col items-center justify-center gap-4 p-8">
                    <div className="relative">
                      <div className={`w-20 h-20 rounded-2xl bg-dark-800 border-2 flex items-center justify-center ${
                        currentTask?.status === 'generating' || currentTask?.status === 'queued'
                          ? 'border-accent-500/50 animate-pulse' : 'border-dark-600/50'
                      }`}>
                        <span className="text-3xl">{currentTask ? '🎬' : '🎥'}</span>
                      </div>
                      <div className="absolute -top-1 -right-1 w-6 h-6 bg-accent-500 rounded-full flex items-center justify-center">
                        <span className="text-[10px] text-white font-bold">AI</span>
                      </div>
                    </div>
                    {error ? (
                      <div className="text-center">
                        <p className="text-sm text-red-400 mb-2">{error}</p>
                        <button onClick={() => setError(null)} className="text-xs text-accent-400 hover:text-accent-300">Dismiss</button>
                      </div>
                    ) : currentTask ? (
                      <div className="text-center space-y-3">
                        <p className={`text-sm ${statusInfo?.color}`}>{statusInfo?.icon} {statusInfo?.text}</p>
                        <div className="w-64 progress-bar mx-auto">
                          <div className="progress-fill" style={{ width: `${Math.max(currentTask.progress * 100, 3)}%` }} />
                        </div>
                        <p className="text-xs text-dark-500">{(currentTask.progress * 100).toFixed(0)}%</p>
                      </div>
                    ) : (
                      <>
                        <p className="text-sm text-dark-400">Ready to create</p>
                        <p className="text-xs text-dark-500 max-w-xs text-center">
                          Describe your viral concept and choose a style. AI will generate a complete short-form video with effects, captions, and beat-synced editing.
                        </p>
                      </>
                    )}
                  </div>
                )}
              </div>
              {currentTask?.videoUrl && (
                <div className="px-5 py-2.5 bg-dark-800/60 flex items-center gap-4 text-xs text-dark-400">
                  <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-emerald-400" /> Ready</span>
                  <span>•</span>
                  <span>{selectedStyle.replace('_', ' ')}</span>
                  <span>•</span>
                  <span className="font-mono">{currentTask.taskId.slice(0, 8)}...</span>
                </div>
              )}
            </div>

            {/* Download */}
            {currentTask?.videoUrl && (
              <div className="glass-panel p-5">
                <h3 className="text-sm font-medium text-dark-200 mb-4 flex items-center gap-2">
                  <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  Download & Share
                </h3>
                <div className="flex gap-2">
                  <a href={currentTask.videoUrl} download
                    className="btn-primary flex-1 flex items-center justify-center gap-2">
                    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                    Download Video
                  </a>
                  <div className="flex gap-1">
                    {[
                      { platform: 'tiktok', icon: '🎵' },
                      { platform: 'instagram_reel', icon: '📱' },
                      { platform: 'youtube', icon: '▶️' },
                    ].map((s) => (
                      <button key={s.platform} className="p-2.5 rounded-lg bg-dark-800 border border-dark-600/30 hover:border-dark-500/50 text-lg"
                        title={`Export for ${s.platform}`}>
                        {s.icon}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Tips */}
            <div className="glass-panel p-5">
              <h4 className="text-xs font-semibold text-dark-300 uppercase tracking-wider mb-3">💡 Pro Tips</h4>
              <ul className="space-y-2 text-xs text-dark-400">
                <li className="flex items-start gap-2">
                  <span className="text-accent-400 mt-0.5">•</span>
                  <span>Keep prompts descriptive: mention mood, lighting, camera movement, and key visual elements</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-accent-400 mt-0.5">•</span>
                  <span>15-second videos perform best on TikTok and Reels</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-accent-400 mt-0.5">•</span>
                  <span>Enable hook generation for maximum retention in the first 3 seconds</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-accent-400 mt-0.5">•</span>
                  <span>Product highlights work best with luxury, perfume, and tech styles</span>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <div className="text-center py-8">
          <p className="text-dark-500 text-xs">
            Powered by Viral Effects Engine · Beat Sync · AI Captions · Hook Generator
          </p>
        </div>
      </div>
    </div>
  );
}

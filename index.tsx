import { useState, useRef, useEffect } from 'react';
import PromptBox from '@/components/PromptBox';
import VideoPreview from '@/components/VideoPreview';
import StyleSelector from '@/components/StyleSelector';
import CameraControls from '@/components/CameraControls';
import TimelineEditor from '@/components/TimelineEditor';
import ExportButton from '@/components/ExportButton';
import SettingsPanel from '@/components/SettingsPanel';
import AudioControls from '@/components/AudioControls';
import axios from 'axios';

type GenerationStatus = 'idle' | 'generating' | 'completed' | 'error';

interface GenerationTask {
  taskId: string;
  status: string;
  progress: number;
  videoUrl?: string;
}

export default function Home() {
  const [prompt, setPrompt] = useState('');
  const [selectedStyle, setSelectedStyle] = useState('cinematic');
  const [cameraPreset, setCameraPreset] = useState('static');
  const [fps, setFps] = useState(30);
  const [resolution, setResolution] = useState('1080p');
  const [duration, setDuration] = useState(5);
  const [audioType, setAudioType] = useState<string | null>(null);
  const [musicStyle, setMusicStyle] = useState('epic');
  const [lighting, setLighting] = useState('natural');
  const [mood, setMood] = useState('neutral');
  const [slowMotion, setSlowMotion] = useState(false);
  const [lipSync, setLipSync] = useState(false);
  const [depthSimulation, setDepthSimulation] = useState(false);
  const [objectTracking, setObjectTracking] = useState(false);
  const [currentTask, setCurrentTask] = useState<GenerationTask | null>(null);
  const [generationHistory, setGenerationHistory] = useState<GenerationTask[]>([]);
  const [showSettings, setShowSettings] = useState(false);
  const [showAudio, setShowAudio] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const statusInterval = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    return () => {
      if (statusInterval.current) {
        clearInterval(statusInterval.current);
      }
    };
  }, []);

  const handleGenerate = async () => {
    if (!prompt.trim()) return;

    setError(null);
    setCurrentTask({ taskId: '', status: 'generating', progress: 0 });

    try {
      const response = await axios.post('/api/generate', {
        prompt: prompt.trim(),
        style: selectedStyle,
        fps,
        duration,
        resolution,
        camera_movement: cameraPreset,
        lighting,
        mood,
        audio_type: audioType,
        music_style: audioType === 'music' ? musicStyle : undefined,
        lip_sync: lipSync,
        slow_motion: slowMotion,
        depth_simulation: depthSimulation,
        object_tracking: objectTracking,
      });

      const { task_id } = response.data;
      const newTask: GenerationTask = { taskId: task_id, status: 'queued', progress: 0 };
      setCurrentTask(newTask);
      setGenerationHistory(prev => [newTask, ...prev.slice(0, 9)]);

      statusInterval.current = setInterval(async () => {
        try {
          const statusResponse = await axios.get(`/api/status/${task_id}`);
          const { status, progress, video_url } = statusResponse.data;

          const updated: GenerationTask = { taskId: task_id, status, progress, videoUrl: video_url };
          setCurrentTask(updated);
          setGenerationHistory(prev =>
            prev.map(t => t.taskId === task_id ? updated : t)
          );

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

  return (
    <div className="min-h-screen">
      <div className="max-w-[1600px] mx-auto px-6 py-8 space-y-8">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold tracking-tight">
              <span className="text-gradient-accent">AI Video</span>
              <span className="text-dark-200">{' '}Studio</span>
            </h1>
            <p className="text-dark-400 mt-1 text-sm">
              Transform your imagination into cinematic reality
            </p>
          </div>
          <div className="flex items-center gap-3">
            <a
              href="/viral"
              className="btn-ghost text-accent-400 hover:text-accent-300 flex items-center gap-1.5"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              Viral Studio
            </a>
            <button
              onClick={() => setShowAudio(!showAudio)}
              className={`btn-ghost ${showAudio ? 'text-accent-400 bg-dark-700' : ''}`}
            >
              <svg className="w-5 h-5 inline mr-1.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
              </svg>
              Audio
            </button>
            <button
              onClick={() => setShowSettings(!showSettings)}
              className={`btn-ghost ${showSettings ? 'text-accent-400 bg-dark-700' : ''}`}
            >
              <svg className="w-5 h-5 inline mr-1.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.066 2.573c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.573 1.066c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.066-2.573c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
              Settings
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
          {/* Left Column - Prompt and Controls */}
          <div className="xl:col-span-7 space-y-6">
            {/* Prompt Box */}
            <PromptBox
              value={prompt}
              onChange={setPrompt}
              onGenerate={handleGenerate}
              isGenerating={currentTask?.status === 'generating' || currentTask?.status === 'queued'}
            />

            {/* Style Selector */}
            <StyleSelector selected={selectedStyle} onSelect={setSelectedStyle} />

            {/* Camera Controls */}
            <CameraControls selected={cameraPreset} onSelect={setCameraPreset} />

            {/* Audio Controls (collapsible) */}
            {showAudio && (
              <AudioControls
                audioType={audioType}
                musicStyle={musicStyle}
                lipSync={lipSync}
                onAudioTypeChange={setAudioType}
                onMusicStyleChange={setMusicStyle}
                onLipSyncChange={setLipSync}
              />
            )}

            {/* Settings Panel (collapsible) */}
            {showSettings && (
              <SettingsPanel
                fps={fps}
                resolution={resolution}
                duration={duration}
                lighting={lighting}
                mood={mood}
                slowMotion={slowMotion}
                depthSimulation={depthSimulation}
                objectTracking={objectTracking}
                onFpsChange={setFps}
                onResolutionChange={setResolution}
                onDurationChange={setDuration}
                onLightingChange={setLighting}
                onMoodChange={setMood}
                onSlowMotionChange={setSlowMotion}
                onDepthSimulationChange={setDepthSimulation}
                onObjectTrackingChange={setObjectTracking}
              />
            )}
          </div>

          {/* Right Column - Preview and Export */}
          <div className="xl:col-span-5 space-y-6">
            {/* Video Preview */}
            <VideoPreview
              task={currentTask}
              error={error}
            />

            {/* Export Button */}
            <ExportButton
              task={currentTask}
              fps={fps}
              resolution={resolution}
            />

            {/* Timeline */}
            <TimelineEditor
              task={currentTask}
              duration={duration}
              fps={fps}
            />
          </div>
        </div>

        {/* Generation History */}
        {generationHistory.length > 0 && (
          <div className="glass-panel p-6">
            <h3 className="text-lg font-semibold text-dark-200 mb-4">Generation History</h3>
            <div className="space-y-2">
              {generationHistory.map((task) => (
                <div
                  key={task.taskId}
                  className="flex items-center gap-4 py-2 px-3 rounded-lg bg-dark-800/40"
                >
                  <span className={`w-2 h-2 rounded-full ${
                    task.status === 'completed' ? 'bg-emerald-400' :
                    task.status === 'failed' ? 'bg-red-400' :
                    task.status === 'generating' || task.status === 'queued' ? 'bg-amber-400 animate-pulse' :
                    'bg-dark-400'
                  }`} />
                  <span className="text-xs font-mono text-dark-400 w-24 truncate">{task.taskId}</span>
                  <span className="text-sm text-dark-300 capitalize">{task.status}</span>
                  {task.status !== 'completed' && task.status !== 'failed' && (
                    <div className="flex-1 progress-bar max-w-[200px]">
                      <div className="progress-fill" style={{ width: `${task.progress * 100}%` }} />
                    </div>
                  )}
                  {task.videoUrl && (
                    <a
                      href={task.videoUrl}
                      className="text-xs text-accent-400 hover:text-accent-300 ml-auto"
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Download
                    </a>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Footer */}
        <div className="text-center py-8">
          <p className="text-dark-500 text-xs">
            Powered by Diffusion Transformers · Temporal Consistency · GAN Upscaling
          </p>
        </div>
      </div>
    </div>
  );
}

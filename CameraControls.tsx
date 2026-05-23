import { useState } from 'react';

interface CameraControlsProps {
  selected: string;
  onSelect: (preset: string) => void;
}

const CAMERA_PRESETS = [
  { id: 'static', label: 'Static', icon: '📌', desc: 'No movement' },
  { id: 'dolly_in', label: 'Dolly In', icon: '🎯', desc: 'Move towards subject' },
  { id: 'dolly_out', label: 'Dolly Out', icon: '↩️', desc: 'Move away from subject' },
  { id: 'track_left', label: 'Track Left', icon: '⬅️', desc: 'Move camera left' },
  { id: 'track_right', label: 'Track Right', icon: '➡️', desc: 'Move camera right' },
  { id: 'pan_left', label: 'Pan Left', icon: '↔️', desc: 'Rotate camera left' },
  { id: 'pan_right', label: 'Pan Right', icon: '🔄', desc: 'Rotate camera right' },
  { id: 'tilt_up', label: 'Tilt Up', icon: '⬆️', desc: 'Tilt camera up' },
  { id: 'tilt_down', label: 'Tilt Down', icon: '⬇️', desc: 'Tilt camera down' },
  { id: 'crane_up', label: 'Crane Up', icon: '🏗️', desc: 'Camera rises' },
  { id: 'crane_down', label: 'Crane Down', icon: '🏗️', desc: 'Camera descends' },
  { id: 'orbit', label: 'Orbit', icon: '🌐', desc: 'Orbit around subject' },
  { id: 'handheld', label: 'Handheld', icon: '📱', desc: 'Shaky camera effect' },
  { id: 'dolly_zoom', label: 'Dolly Zoom', icon: '🌀', desc: 'Vertigo effect' },
  { id: 'aerial', label: 'Aerial', icon: '🦅', desc: 'Bird\'s eye view' },
];

export default function CameraControls({ selected, onSelect }: CameraControlsProps) {
  const [showAll, setShowAll] = useState(false);
  const displayed = showAll ? CAMERA_PRESETS : CAMERA_PRESETS.slice(0, 8);

  const selectedPreset = CAMERA_PRESETS.find(p => p.id === selected);

  return (
    <div className="glass-panel p-5">
      <div className="flex items-center justify-between mb-4">
        <label className="text-sm font-medium text-dark-200 flex items-center gap-2">
          <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 13a3 3 0 11-6 0 3 3 0 016 0z" />
          </svg>
          Camera Movement
        </label>
        <button
          onClick={() => setShowAll(!showAll)}
          className="text-xs text-dark-400 hover:text-dark-300"
        >
          {showAll ? 'Show less' : `+${CAMERA_PRESETS.length - 8} more`}
        </button>
      </div>

      <div className="grid grid-cols-4 gap-2">
        {displayed.map((preset) => (
          <button
            key={preset.id}
            onClick={() => onSelect(preset.id)}
            className={`
              relative flex flex-col items-center gap-1.5 p-2.5 rounded-xl
              border transition-all duration-200
              ${selected === preset.id
                ? 'border-accent-500/40 bg-accent-500/10 shadow-sm shadow-accent-500/5'
                : 'border-dark-600/30 hover:border-dark-500/50 bg-dark-800/40'
              }
            `}
            title={preset.desc}
          >
            <span className="text-lg">{preset.icon}</span>
            <span className={`text-[10px] font-medium leading-tight ${
              selected === preset.id ? 'text-accent-300' : 'text-dark-400'
            }`}>
              {preset.label}
            </span>
          </button>
        ))}
      </div>

      {selectedPreset && (
        <div className="mt-3 pt-3 border-t border-dark-600/20">
          <p className="text-xs text-dark-500">
            <span className="text-dark-400 font-medium">{selectedPreset.icon} {selectedPreset.label}:</span>{' '}
            {selectedPreset.desc}
          </p>
        </div>
      )}
    </div>
  );
}

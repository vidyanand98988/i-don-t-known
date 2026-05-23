import { useState } from 'react';

interface StyleSelectorProps {
  selected: string;
  onSelect: (style: string) => void;
}

const STYLES = [
  { id: 'cinematic', label: 'Cinematic', icon: '🎬', gradient: 'from-amber-500/20 to-orange-500/20', border: 'border-amber-500/30' },
  { id: 'realistic', label: 'Realistic', icon: '📷', gradient: 'from-blue-500/20 to-sky-500/20', border: 'border-blue-500/30' },
  { id: 'anime', label: 'Anime', icon: '🎌', gradient: 'from-pink-500/20 to-purple-500/20', border: 'border-pink-500/30' },
  { id: '3d_animated', label: '3D Animated', icon: '🧸', gradient: 'from-emerald-500/20 to-teal-500/20', border: 'border-emerald-500/30' },
  { id: 'cyberpunk', label: 'Cyberpunk', icon: '🌃', gradient: 'from-cyan-500/20 to-purple-500/20', border: 'border-cyan-500/30' },
  { id: 'fantasy', label: 'Fantasy', icon: '🧙', gradient: 'from-violet-500/20 to-fuchsia-500/20', border: 'border-violet-500/30' },
  { id: 'noir', label: 'Noir', icon: '🕶️', gradient: 'from-gray-500/20 to-zinc-500/20', border: 'border-gray-500/30' },
  { id: 'oil_painting', label: 'Oil Painting', icon: '🎨', gradient: 'from-rose-500/20 to-amber-500/20', border: 'border-rose-500/30' },
  { id: 'sketch', label: 'Sketch', icon: '✏️', gradient: 'from-stone-500/20 to-neutral-500/20', border: 'border-stone-500/30' },
  { id: 'pixel_art', label: 'Pixel Art', icon: '🕹️', gradient: 'from-lime-500/20 to-green-500/20', border: 'border-lime-500/30' },
];

export default function StyleSelector({ selected, onSelect }: StyleSelectorProps) {
  const [showAll, setShowAll] = useState(false);
  const displayed = showAll ? STYLES : STYLES.slice(0, 6);

  return (
    <div className="glass-panel p-5">
      <div className="flex items-center justify-between mb-4">
        <label className="text-sm font-medium text-dark-200 flex items-center gap-2">
          <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
          </svg>
          Style
        </label>
        <button
          onClick={() => setShowAll(!showAll)}
          className="text-xs text-dark-400 hover:text-dark-300"
        >
          {showAll ? 'Show less' : `+${STYLES.length - 6} more`}
        </button>
      </div>

      <div className="grid grid-cols-3 md:grid-cols-6 gap-2">
        {displayed.map((style) => (
          <button
            key={style.id}
            onClick={() => onSelect(style.id)}
            className={`
              relative flex flex-col items-center gap-2 p-3 rounded-xl
              border transition-all duration-200
              ${selected === style.id
                ? `${style.border} bg-gradient-to-br ${style.gradient} shadow-sm`
                : 'border-dark-600/30 hover:border-dark-500/50 bg-dark-800/40'
              }
            `}
          >
            <span className="text-xl">{style.icon}</span>
            <span className={`text-[11px] font-medium leading-tight text-center ${
              selected === style.id ? 'text-dark-100' : 'text-dark-400'
            }`}>
              {style.label}
            </span>
            {selected === style.id && (
              <div className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-accent-400" />
            )}
          </button>
        ))}
      </div>
    </div>
  );
}

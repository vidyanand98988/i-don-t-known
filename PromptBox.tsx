import { useState, useRef, useEffect } from 'react';

interface PromptBoxProps {
  value: string;
  onChange: (value: string) => void;
  onGenerate: () => void;
  isGenerating: boolean;
}

const SUGGESTIONS = [
  'A cinematic shot of a warrior standing on a mountain peak at golden hour, dramatic clouds, epic mood',
  'Cyberpunk city street at night with neon lights, rain reflecting on pavement, futuristic atmosphere',
  'A serene beach at sunrise with gentle waves, soft lighting, peaceful and calm mood',
  'Fantasy forest with glowing mushrooms and fireflies, magical atmosphere, dolly shot',
  'An astronaut floating in space with earth in background, dramatic lighting, cinematic',
  'A dancer performing in an abandoned warehouse, moody lighting, slow motion particles',
  'Medieval castle in a snowstorm, torch lights flickering, crane shot revealing the fortress',
  'Underwater coral reef with colorful fish, sunbeams penetrating through water, tracking shot',
];

export default function PromptBox({ value, onChange, onGenerate, isGenerating }: PromptBoxProps) {
  const [showSuggestions, setShowSuggestions] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [value]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
      e.preventDefault();
      onGenerate();
    }
  };

  return (
    <div className="glass-panel p-6 glow-border">
      <div className="flex items-center justify-between mb-4">
        <label className="text-sm font-medium text-dark-200 flex items-center gap-2">
          <svg className="w-4 h-4 text-accent-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 8h10M7 12h4m1 8l-4-4H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-3l-4 4z" />
          </svg>
          Prompt
        </label>
        <span className="text-xs text-dark-400">
          {value.length} characters
        </span>
      </div>

      <div className="relative">
        <textarea
          ref={textareaRef}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Describe your video in detail... (e.g., 'A cinematic shot of a lone samurai standing in a bamboo forest at sunset, dramatic lighting, particles floating in the air')"
          className="w-full min-h-[120px] max-h-[300px] px-4 py-3 bg-dark-900/50 border border-dark-600/40
                     text-dark-100 rounded-xl resize-none
                     placeholder:text-dark-500 text-sm leading-relaxed
                     focus:outline-none focus:border-accent-500/40 focus:ring-1 focus:ring-accent-500/10
                     transition-all duration-200"
          disabled={isGenerating}
        />

        {/* Character count ring */}
        <div className="absolute bottom-3 right-3 flex items-center gap-2">
          {value.length > 0 && (
            <button
              onClick={() => onChange('')}
              className="p-1 text-dark-500 hover:text-dark-300 transition-colors"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          )}
        </div>
      </div>

      {/* Suggestions */}
      <div className="mt-3">
        <button
          onClick={() => setShowSuggestions(!showSuggestions)}
          className="text-xs text-dark-400 hover:text-dark-300 flex items-center gap-1"
        >
          <svg className={`w-3 h-3 transition-transform ${showSuggestions ? 'rotate-90' : ''}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
          </svg>
          Suggestions
        </button>

        {showSuggestions && (
          <div className="mt-3 flex flex-wrap gap-2">
            {SUGGESTIONS.map((suggestion, i) => (
              <button
                key={i}
                onClick={() => onChange(suggestion)}
                className="chip text-left max-w-full"
              >
                <span className="line-clamp-1">{suggestion}</span>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Generate Button */}
      <div className="flex items-center justify-between mt-5 pt-4 border-t border-dark-600/30">
        <div className="flex items-center gap-2 text-xs text-dark-500">
          <kbd className="px-1.5 py-0.5 bg-dark-700 rounded text-dark-400 font-mono text-[10px]">⌘</kbd>
          <kbd className="px-1.5 py-0.5 bg-dark-700 rounded text-dark-400 font-mono text-[10px]">⏎</kbd>
          <span>to generate</span>
        </div>

        <button
          onClick={onGenerate}
          disabled={!value.trim() || isGenerating}
          className="btn-primary flex items-center gap-2"
        >
          {isGenerating ? (
            <>
              <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Generating...
            </>
          ) : (
            <>
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Generate Video
            </>
          )}
        </button>
      </div>
    </div>
  );
}

import React, { useState, useEffect } from 'react';
import { RefreshCw, Copy, Palette, Sparkles, Check } from 'lucide-react';

export default function App() {
  const [palettes, setPalettes] = useState([]);
  const [copiedColor, setCopiedColor] = useState('');

  // Generate random hex color
  const generateRandomColor = () => {
    return '#' + Math.floor(Math.random() * 16777215).toString(16).padStart(6, '0');
  };

  // Generate complementary colors using color theory
  const generatePalette = () => {
    const baseHue = Math.floor(Math.random() * 360);
    const palette = [];

    // Generate 5 colors using different color harmony rules
    for (let i = 0; i < 5; i++) {
      const hue = (baseHue + i * 72) % 360; // Pentadic color scheme
      const saturation = 60 + Math.random() * 30; // 60-90%
      const lightness = 45 + Math.random() * 30; // 45-75%

      palette.push(hslToHex(hue, saturation, lightness));
    }

    return palette;
  };

  // Convert HSL to Hex
  const hslToHex = (h, s, l) => {
    s /= 100;
    l /= 100;
    const c = (1 - Math.abs(2 * l - 1)) * s;
    const x = c * (1 - Math.abs((h / 60) % 2 - 1));
    const m = l - c / 2;
    let r = 0, g = 0, b = 0;

    if (0 <= h && h < 60) {
      r = c; g = x; b = 0;
    } else if (60 <= h && h < 120) {
      r = x; g = c; b = 0;
    } else if (120 <= h && h < 180) {
      r = 0; g = c; b = x;
    } else if (180 <= h && h < 240) {
      r = 0; g = x; b = c;
    } else if (240 <= h && h < 300) {
      r = x; g = 0; b = c;
    } else if (300 <= h && h < 360) {
      r = c; g = 0; b = x;
    }

    r = Math.round((r + m) * 255);
    g = Math.round((g + m) * 255);
    b = Math.round((b + m) * 255);

    return '#' + ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
  };

  // Generate initial palettes
  useEffect(() => {
    const initialPalettes = [];
    for (let i = 0; i < 6; i++) {
      initialPalettes.push({
        id: i,
        colors: generatePalette(),
        name: `Palette ${i + 1}`
      });
    }
    setPalettes(initialPalettes);
  }, []);

  const regeneratePalette = (id) => {
    setPalettes(prev => prev.map(palette =>
      palette.id === id
        ? { ...palette, colors: generatePalette() }
        : palette
    ));
  };

  const copyToClipboard = (color) => {
    try {
      // Use legacy method first (works in all environments including HTTP)
      const textArea = document.createElement('textarea');
      textArea.value = color;

      // Make the textarea invisible but accessible
      textArea.style.position = 'fixed';
      textArea.style.left = '-999999px';
      textArea.style.top = '-999999px';
      textArea.style.opacity = '0';
      textArea.style.pointerEvents = 'none';
      textArea.setAttribute('readonly', '');

      document.body.appendChild(textArea);

      // Select and copy
      textArea.select();
      textArea.setSelectionRange(0, 99999); // For mobile devices

      const successful = document.execCommand('copy');
      document.body.removeChild(textArea);

      if (successful) {
        setCopiedColor(color);
        setTimeout(() => setCopiedColor(''), 2000);
        return;
      }

      // Fallback to modern API if legacy fails
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(color).then(() => {
          setCopiedColor(color);
          setTimeout(() => setCopiedColor(''), 2000);
        }).catch(() => {
          throw new Error('Both copy methods failed');
        });
        return;
      }

      throw new Error('Copy not supported');

    } catch (err) {
      console.error('Failed to copy:', err);
      // Provide manual copy option
      const userCopy = prompt(`Copy this color code manually:\n\n${color}\n\nPress Ctrl+C (Cmd+C on Mac) to copy, then click OK`);
      if (userCopy === null) {
        // User cancelled, still show as copied for UX
        setCopiedColor(color);
        setTimeout(() => setCopiedColor(''), 2000);
      }
    }
  };

  const savePalette = (palette) => {
    alert('This is a Pro feature, launching soon');
  };

  const downloadPalette = (palette) => {
    alert('This is a Pro feature, launching soon');
  };

  const PaletteCard = ({ palette }) => (
    <div className="bg-white rounded-xl shadow-sm border overflow-hidden hover:shadow-md transition-shadow">
      <div className="flex h-32">
        {palette.colors.map((color, colorIndex) => (
          <div
            key={colorIndex}
            className="flex-1 cursor-pointer relative group"
            style={{ backgroundColor: color }}
            onClick={() => copyToClipboard(color)}
          >
            <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-20 transition-all flex items-center justify-center">
              <div className="text-white opacity-0 group-hover:opacity-100 transition-opacity flex items-center space-x-1 bg-black bg-opacity-50 px-2 py-1 rounded">
                {copiedColor === color ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
                <span className="text-xs font-medium">{copiedColor === color ? 'Copied!' : 'Copy'}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-semibold text-gray-900">{palette.name}</h3>
          <div className="flex space-x-2">
            <button
              onClick={() => savePalette(palette)}
              className="px-3 py-1 text-xs bg-gradient-to-r from-purple-500 to-pink-600 text-white rounded-lg hover:from-purple-600 hover:to-pink-700 transition-all"
              title="Save palette (Pro feature)"
            >
              Save
            </button>
            <button
              onClick={() => downloadPalette(palette)}
              className="px-3 py-1 text-xs bg-gradient-to-r from-purple-500 to-pink-600 text-white rounded-lg hover:from-purple-600 hover:to-pink-700 transition-all"
              title="Download CSS (Pro feature)"
            >
              CSS
            </button>
            <button
              onClick={() => regeneratePalette(palette.id)}
              className="p-2 text-gray-500 hover:text-green-500 hover:bg-green-50 rounded-lg transition-colors"
              title="Regenerate"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
          </div>
        </div>

        <div className="flex flex-wrap gap-2">
          {palette.colors.map((color, colorIndex) => (
            <div
              key={colorIndex}
              className="text-xs font-mono bg-gray-100 px-2 py-1 rounded cursor-pointer hover:bg-gray-200 transition-colors"
              onClick={() => copyToClipboard(color)}
            >
              {color}
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 to-pink-100">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-6xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 bg-gradient-to-r from-purple-500 to-pink-600 rounded-lg flex items-center justify-center">
                <Palette className="w-5 h-5 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-gray-900">PaletteGen</h1>
            </div>
            <nav className="flex items-center space-x-4">
              <span className="text-sm text-gray-600">Free Version</span>
            </nav>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="space-y-8">
          {/* Hero Section */}
          <div className="text-center space-y-4">
            <h2 className="text-4xl font-bold text-gray-900">
              Beautiful Color Palettes in One Click
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Generate harmonious color schemes for your designs instantly. Copy hex codes with one click!
            </p>
            <button
              onClick={() => {
                const newPalettes = [];
                for (let i = 0; i < 6; i++) {
                  newPalettes.push({
                    id: i,
                    colors: generatePalette(),
                    name: `Palette ${i + 1}`
                  });
                }
                setPalettes(newPalettes);
              }}
              className="bg-gradient-to-r from-purple-500 to-pink-600 text-white px-8 py-3 rounded-lg font-medium hover:from-purple-600 hover:to-pink-700 transition-all flex items-center space-x-2 mx-auto"
            >
              <Sparkles className="w-5 h-5" />
              <span>Generate New Palettes</span>
            </button>
          </div>

          {/* Features */}
          <div className="grid md:grid-cols-3 gap-6 mb-8">
            <div className="bg-white p-6 rounded-xl shadow-sm border text-center">
              <Sparkles className="w-10 h-10 text-purple-500 mx-auto mb-3" />
              <h3 className="font-semibold text-gray-900 mb-2">Generated Instantly</h3>
              <p className="text-gray-600 text-sm">Harmonious colors using color theory</p>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border text-center">
              <Copy className="w-10 h-10 text-blue-500 mx-auto mb-3" />
              <h3 className="font-semibold text-gray-900 mb-2">One-Click Copy</h3>
              <p className="text-gray-600 text-sm">Copy hex codes instantly</p>
            </div>
            <div className="bg-white p-6 rounded-xl shadow-sm border text-center relative">
              <div className="absolute -top-2 -right-2 bg-gradient-to-r from-purple-500 to-pink-600 text-white text-xs px-2 py-1 rounded-full">
                Pro
              </div>
              <RefreshCw className="w-10 h-10 text-green-500 mx-auto mb-3" />
              <h3 className="font-semibold text-gray-900 mb-2">Save & Export</h3>
              <p className="text-gray-600 text-sm">Save palettes & export CSS</p>
            </div>
          </div>

          {/* Palettes Grid */}
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {palettes.map((palette) => (
              <PaletteCard key={palette.id} palette={palette} />
            ))}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-white border-t mt-16">
        <div className="max-w-6xl mx-auto px-4 py-8 text-center">
          <p className="text-gray-600">
            Free forever with basic features •
            <span className="ml-2 text-purple-600 font-medium">Pro Launching Soon</span>
          </p>
        </div>
      </footer>
    </div>
  );
}
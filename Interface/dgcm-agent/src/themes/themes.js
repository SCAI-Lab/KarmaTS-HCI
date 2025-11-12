/**
 * Theme definitions for KarmaTS
 * Each theme includes colors, gradients, and styling tokens
 */

export const themes = {
  default: {
    name: 'Default Orange',
    id: 'default',
    colors: {
      primary: '#F97316',
      primaryLight: '#FB923C',
      primaryDark: '#EA580C',
      primaryLighter: '#FDBA74',
      primaryLightest: '#FFF7ED',
      header: {
        from: 'rgba(14, 165, 233, 0.95)',
        to: 'rgba(2, 132, 199, 0.95)',
        shadow: 'rgba(14, 165, 233, 0.15)'
      },
      panel: {
        from: '#FB923C',
        to: '#F97316'
      },
      background: {
        from: '#F9FAFB',
        to: '#F3F4F6'
      },
      text: {
        primary: '#1F2937',
        secondary: '#6B7280',
        muted: '#9CA3AF'
      },
      border: '#E5E7EB',
      sidebar: {
        active: '#FFF7ED',
        activeBorder: '#FDBA74',
        activeText: '#C2410C'
      }
    }
  },
  blue: {
    name: 'Ocean Blue',
    id: 'blue',
    colors: {
      primary: '#0EA5E9',
      primaryLight: '#38BDF8',
      primaryDark: '#0284C7',
      primaryLighter: '#7DD3FC',
      primaryLightest: '#F0F9FF',
      header: {
        from: 'rgba(14, 165, 233, 0.95)',
        to: 'rgba(2, 132, 199, 0.95)',
        shadow: 'rgba(14, 165, 233, 0.15)'
      },
      panel: {
        from: '#38BDF8',
        to: '#0EA5E9'
      },
      background: {
        from: '#F0F9FF',
        to: '#E0F2FE'
      },
      text: {
        primary: '#0F172A',
        secondary: '#475569',
        muted: '#94A3B8'
      },
      border: '#CBD5E1',
      sidebar: {
        active: '#E0F2FE',
        activeBorder: '#7DD3FC',
        activeText: '#0369A1'
      }
    }
  },
  purple: {
    name: 'Royal Purple',
    id: 'purple',
    colors: {
      primary: '#8B5CF6',
      primaryLight: '#A78BFA',
      primaryDark: '#7C3AED',
      primaryLighter: '#C4B5FD',
      primaryLightest: '#F5F3FF',
      header: {
        from: 'rgba(139, 92, 246, 0.95)',
        to: 'rgba(124, 58, 237, 0.95)',
        shadow: 'rgba(139, 92, 246, 0.15)'
      },
      panel: {
        from: '#A78BFA',
        to: '#8B5CF6'
      },
      background: {
        from: '#FAF5FF',
        to: '#F3E8FF'
      },
      text: {
        primary: '#1E1B4B',
        secondary: '#6366F1',
        muted: '#A5B4FC'
      },
      border: '#E9D5FF',
      sidebar: {
        active: '#F3E8FF',
        activeBorder: '#C4B5FD',
        activeText: '#6D28D9'
      }
    }
  },
  green: {
    name: 'Forest Green',
    id: 'green',
    colors: {
      primary: '#10B981',
      primaryLight: '#34D399',
      primaryDark: '#059669',
      primaryLighter: '#6EE7B7',
      primaryLightest: '#ECFDF5',
      header: {
        from: 'rgba(16, 185, 129, 0.95)',
        to: 'rgba(5, 150, 105, 0.95)',
        shadow: 'rgba(16, 185, 129, 0.15)'
      },
      panel: {
        from: '#34D399',
        to: '#10B981'
      },
      background: {
        from: '#F0FDF4',
        to: '#DCFCE7'
      },
      text: {
        primary: '#064E3B',
        secondary: '#047857',
        muted: '#6EE7B7'
      },
      border: '#BBF7D0',
      sidebar: {
        active: '#D1FAE5',
        activeBorder: '#6EE7B7',
        activeText: '#047857'
      }
    }
  },
  dark: {
    name: 'Dark Mode',
    id: 'dark',
    colors: {
      primary: '#F97316',
      primaryLight: '#FB923C',
      primaryDark: '#EA580C',
      primaryLighter: '#FDBA74',
      primaryLightest: '#1F2937',
      header: {
        from: 'rgba(31, 41, 55, 0.95)',
        to: 'rgba(17, 24, 39, 0.95)',
        shadow: 'rgba(0, 0, 0, 0.3)'
      },
      panel: {
        from: '#374151',
        to: '#1F2937'
      },
      background: {
        from: '#111827',
        to: '#0F172A'
      },
      text: {
        primary: '#F9FAFB',
        secondary: '#D1D5DB',
        muted: '#9CA3AF'
      },
      border: '#374151',
      sidebar: {
        active: '#374151',
        activeBorder: '#4B5563',
        activeText: '#F97316'
      }
    }
  },
  rose: {
    name: 'Rose Pink',
    id: 'rose',
    colors: {
      primary: '#F43F5E',
      primaryLight: '#FB7185',
      primaryDark: '#E11D48',
      primaryLighter: '#FDA4AF',
      primaryLightest: '#FFF1F2',
      header: {
        from: 'rgba(244, 63, 94, 0.95)',
        to: 'rgba(225, 29, 72, 0.95)',
        shadow: 'rgba(244, 63, 94, 0.15)'
      },
      panel: {
        from: '#FB7185',
        to: '#F43F5E'
      },
      background: {
        from: '#FFF1F2',
        to: '#FFE4E6'
      },
      text: {
        primary: '#881337',
        secondary: '#BE123C',
        muted: '#FDA4AF'
      },
      border: '#FECDD3',
      sidebar: {
        active: '#FFE4E6',
        activeBorder: '#FDA4AF',
        activeText: '#BE123C'
      }
    }
  }
}

/**
 * Get theme by ID
 */
export function getTheme(themeId) {
  return themes[themeId] || themes.default
}

/**
 * Get all available themes
 */
export function getAllThemes() {
  return Object.values(themes)
}


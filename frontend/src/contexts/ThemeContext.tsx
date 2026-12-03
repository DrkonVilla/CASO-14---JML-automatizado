import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { ApiService } from '../services/api';

export type ThemeMode = 'dark' | 'light';
export type ChangeSource = 'manual' | 'voice' | 'chatbot';

interface ThemeContextType {
  theme: ThemeMode;
  isDark: boolean;
  setTheme: (nextTheme: ThemeMode, source?: ChangeSource) => void;
  toggleTheme: (source?: ChangeSource) => void;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

const applyThemeToDOM = (mode: ThemeMode) => {
  const root = document.documentElement;
  if (mode === 'light') {
    root.classList.remove('dark');
    root.classList.add('light');
  } else {
    root.classList.remove('light');
    root.classList.add('dark');
  }
};

export const ThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [theme, setThemeState] = useState<ThemeMode>(() => {
    const saved = localStorage.getItem('jml_theme');
    return saved === 'light' || saved === 'dark' ? saved : 'dark';
  });

  useEffect(() => {
    applyThemeToDOM(theme);
    localStorage.setItem('jml_theme', theme);
  }, [theme]);

  const setTheme = useCallback((nextTheme: ThemeMode, source: ChangeSource = 'manual') => {
    setThemeState((prev) => {
      if (prev !== nextTheme) {
        ApiService.logUIEvent('THEME_CHANGE', 'UI_THEME', {
          from: prev,
          to: nextTheme,
          source
        });
      }
      return nextTheme;
    });
  }, []);

  const toggleTheme = useCallback(
    (source: ChangeSource = 'manual') => {
      setTheme(theme === 'dark' ? 'light' : 'dark', source);
    },
    [theme, setTheme]
  );

  return (
    <ThemeContext.Provider
      value={{
        theme,
        isDark: theme === 'dark',
        setTheme,
        toggleTheme
      }}
    >
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => {
  const ctx = useContext(ThemeContext);
  if (!ctx) {
    throw new Error('useTheme must be used within a ThemeProvider');
  }
  return ctx;
};

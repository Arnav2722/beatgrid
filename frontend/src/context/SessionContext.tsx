// import React, { createContext, useContext, useState, useCallback } from 'react';
// import type { Song, SongAnalysis, CompatibilityResult, Mix, User } from '../types';

// export interface SongSlot {
//   song: Song | null;
//   analysis: SongAnalysis | null;
//   file: File | null;
// }

// interface SessionState {
//   user: User | null;
//   slots: SongSlot[];        // always length 3; slots[2] is the optional third deck
//   compatibility: CompatibilityResult | null;
//   mix: Mix | null;
// }

// interface SessionContextValue extends SessionState {
//   setUser: (user: User | null) => void;
//   setSlot: (index: number, slot: Partial<SongSlot>) => void;
//   setCompatibility: (result: CompatibilityResult | null) => void;
//   setMix: (mix: Mix | null) => void;
//   reset: () => void;
// }

// const emptySlot = (): SongSlot => ({ song: null, analysis: null, file: null });

// const defaultState: SessionState = {
//   user: null,
//   slots: [emptySlot(), emptySlot(), emptySlot()],
//   compatibility: null,
//   mix: null,
// };

// const SessionContext = createContext<SessionContextValue | null>(null);

// export function SessionProvider({ children }: { children: React.ReactNode }) {
//   const [state, setState] = useState<SessionState>(defaultState);

//   const setUser = useCallback((user: User | null) => {
//     setState((s) => ({ ...s, user }));
//   }, []);

//   const setSlot = useCallback((index: number, partial: Partial<SongSlot>) => {
//     setState((s) => {
//       const newSlots = [...s.slots];
//       newSlots[index] = { ...newSlots[index], ...partial };
//       return { ...s, slots: newSlots };
//     });
//   }, []);

//   const setCompatibility = useCallback((compatibility: CompatibilityResult | null) => {
//     setState((s) => ({ ...s, compatibility }));
//   }, []);

//   const setMix = useCallback((mix: Mix | null) => {
//     setState((s) => ({ ...s, mix }));
//   }, []);

//   const reset = useCallback(() => {
//     setState(defaultState);
//   }, []);

//   return (
//     <SessionContext.Provider value={{ ...state, setUser, setSlot, setCompatibility, setMix, reset }}>
//       {children}
//     </SessionContext.Provider>
//   );
// }

// export function useSession() {
//   const ctx = useContext(SessionContext);
//   if (!ctx) throw new Error('useSession must be used inside SessionProvider');
//   return ctx;
// }

import React, { createContext, useContext, useState, useCallback } from "react";
import type {
  Song,
  SongAnalysis,
  CompatibilityResult,
  Mix,
  User,
} from "../types";

export interface SongSlot {
  song: Song | null;
  analysis: SongAnalysis | null;
  file: File | null;
}

interface SessionState {
  user: User | null;
  slots: SongSlot[]; // Dynamic length (minimum 2 decks, expandable to N decks)
  compatibility: CompatibilityResult | null;
  mix: Mix | null;
}

interface SessionContextValue extends SessionState {
  setUser: (user: User | null) => void;
  setSlot: (index: number, slot: Partial<SongSlot>) => void;
  addSlot: () => void;
  removeSlot: (index: number) => void;
  setCompatibility: (result: CompatibilityResult | null) => void;
  setMix: (mix: Mix | null) => void;
  reset: () => void;
}

const emptySlot = (): SongSlot => ({ song: null, analysis: null, file: null });

const createInitialState = (): SessionState => ({
  user: null,
  slots: [emptySlot(), emptySlot()],
  compatibility: null,
  mix: null,
});

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<SessionState>(createInitialState);

  const setUser = useCallback((user: User | null) => {
    setState((s) => ({ ...s, user }));
  }, []);

  const setSlot = useCallback((index: number, partial: Partial<SongSlot>) => {
    setState((s) => {
      const newSlots = [...s.slots];
      while (newSlots.length <= index) {
        newSlots.push(emptySlot());
      }
      newSlots[index] = { ...newSlots[index], ...partial };
      return {
        ...s,
        slots: newSlots,
        // Clear stale compatibility if track files changed
        compatibility: partial.file !== undefined ? null : s.compatibility,
      };
    });
  }, []);

  const addSlot = useCallback(() => {
    setState((s) => ({
      ...s,
      slots: [...s.slots, emptySlot()],
      compatibility: null,
    }));
  }, []);

  const removeSlot = useCallback((index: number) => {
    setState((s) => {
      if (s.slots.length <= 2) {
        const cleared = [...s.slots];
        cleared[index] = emptySlot();
        return { ...s, slots: cleared, compatibility: null };
      }
      const filtered = s.slots.filter((_, i) => i !== index);
      return { ...s, slots: filtered, compatibility: null };
    });
  }, []);

  const setCompatibility = useCallback(
    (compatibility: CompatibilityResult | null) => {
      setState((s) => ({ ...s, compatibility }));
    },
    [],
  );

  const setMix = useCallback((mix: Mix | null) => {
    setState((s) => ({ ...s, mix }));
  }, []);

  const reset = useCallback(() => {
    setState((s) => ({
      ...createInitialState(),
      user: s.user,
    }));
  }, []);

  return (
    <SessionContext.Provider
      value={{
        ...state,
        setUser,
        setSlot,
        addSlot,
        removeSlot,
        setCompatibility,
        setMix,
        reset,
      }}
    >
      {children}
    </SessionContext.Provider>
  );
}

export function useSession() {
  const ctx = useContext(SessionContext);
  if (!ctx) throw new Error("useSession must be used inside SessionProvider");
  return ctx;
}
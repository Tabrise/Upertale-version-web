// src/useAxes.ts
import { useEffect, useRef } from 'react';
import axios from 'axios';

export function useAxes() {
  const state = useRef({left:false, right:false, up:false, down:false});

  useEffect(() => {
    const down = (e: KeyboardEvent) => {
      if (['ArrowLeft','q','Q','a','A'].includes(e.key)) state.current.left = true;
      if (['ArrowRight','d','D'].includes(e.key)) state.current.right = true;
      if (['ArrowUp','z','Z','w','W'].includes(e.key)) state.current.up = true;
      if (['ArrowDown','s','S'].includes(e.key)) state.current.down = true;
    };
    const up = (e: KeyboardEvent) => {
      if (['ArrowLeft','q','Q','a','A'].includes(e.key)) state.current.left = false;
      if (['ArrowRight','d','D'].includes(e.key)) state.current.right = false;
      if (['ArrowUp','z','Z','w','W'].includes(e.key)) state.current.up = false;
      if (['ArrowDown','s','S'].includes(e.key)) state.current.down = false;
    };
    window.addEventListener('keydown', down);
    window.addEventListener('keyup', up);

    const id = setInterval(async () => {
      const ax = (state.current.right ? 1 : 0) - (state.current.left ? 1 : 0);
      const ay = (state.current.down ? 1 : 0) - (state.current.up ? 1 : 0);
      try {
        await axios.post(`${import.meta.env.VITE_API_URL}/control/`, { ax, ay }, { timeout: 200 });
      } catch {}
    }, 33); // ~30 Hz

    return () => {
      clearInterval(id);
      window.removeEventListener('keydown', down);
      window.removeEventListener('keyup', up);
    };
  }, []);
}

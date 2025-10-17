// src/Leaderboard.tsx
import { useEffect, useState } from "react";
import { getLeaderboard } from "./api";

export default function Leaderboard() {
  const [rows, setRows] = useState<any[]>([]);
  useEffect(() => { getLeaderboard().then(setRows).catch(console.error); }, []);
  return (
    <div>
      <h2>Leaderboard</h2>
      <ol>
        {rows.map((r) => (
          <li key={r.id}>
            {r.player_name} — {r.seconds.toFixed(2)}s
          </li>
        ))}
      </ol>
    </div>
  );
}

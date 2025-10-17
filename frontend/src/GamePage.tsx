import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";

const API = "http://localhost:8000";
const SCORE_API = "http://localhost:8000/api/scores/";
const GAME_W = 800;
const GAME_H = 600;

/** Image MJPEG qui ne re-rend JAMAIS (évite le flicker). */
const StreamImage = React.memo(function StreamImage(props: {
  src: string;
  onDown: (x:number, y:number)=>void;
  onMove: (x:number, y:number)=>void;
  onUp: ()=>void;
}) {
  const imgRef = useRef<HTMLImageElement>(null);

  // style mémoïsé pour ne pas recréer l'objet à chaque render
  const imgStyle = useMemo<React.CSSProperties>(() => ({
    border: "1px solid #444",
    width: GAME_W,
    height: GAME_H,
    objectFit: "contain",
    cursor: "crosshair",
    display: "block"
  }), []);

  // helpers coords
  const getCoords = useCallback((ev: MouseEvent) => {
    const el = imgRef.current!;
    const rect = el.getBoundingClientRect();
    const rx = ev.clientX - rect.left;
    const ry = ev.clientY - rect.top;
    const x = Math.max(0, Math.min(GAME_W, (rx/rect.width)*GAME_W));
    const y = Math.max(0, Math.min(GAME_H, (ry/rect.height)*GAME_H));
    return { x, y };
  }, []);

  useEffect(() => {
    const el = imgRef.current!;
    let pressed = false;

    const handleDown = (e: MouseEvent) => {
      pressed = true;
      const {x,y} = getCoords(e);
      props.onDown(x,y);
    };
    const handleMove = (e: MouseEvent) => {
      if (!pressed) return;
      const {x,y} = getCoords(e);
      props.onMove(x,y);
    };
    const handleUp = (_e: MouseEvent) => {
      if (!pressed) return;
      pressed = false;
      props.onUp();
    };

    el.addEventListener("mousedown", handleDown);
    window.addEventListener("mousemove", handleMove);
    window.addEventListener("mouseup", handleUp);

    return () => {
      el.removeEventListener("mousedown", handleDown);
      window.removeEventListener("mousemove", handleMove);
      window.removeEventListener("mouseup", handleUp);
    };
  }, [getCoords, props]);

  // on fixe l’attribut src une seule fois (pas de changement -> pas de reload)
  return <img ref={imgRef} src={props.src} alt="Upertale stream" style={imgStyle} draggable={false} />;
});

export default function GamePage(){
  const [started, setStarted] = useState(false);
  const [hp, setHp] = useState<number>(0);
  const [time, setTime] = useState<number>(0);
  const [running, setRunning] = useState(false);
  const [showSave, setShowSave] = useState(false);
  const [playerName, setPlayerName] = useState("");

  const startGame = useCallback(async () => {
    await fetch(`${API}/game/start/`);
    await fetch(`${API}/control/mode/`, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({mode:"remote"})
    });
    setStarted(true);
  }, []);

  const stopAndPrompt = useCallback(async (finalTime?: number) => {
    await fetch(`${API}/game/stop/`, { method: "POST" });
    setRunning(false);
    setShowSave(true);
    if (typeof finalTime === "number") setTime(finalTime);
  }, []);

  // polling état jeu (ne touche pas au composant StreamImage)
  useEffect(()=>{
    let id: number | undefined;
    const tick = async () => {
      try{
        const r = await fetch(`${API}/game/state/`, { cache: "no-store" });
        const s = await r.json();
        setRunning(!!s.running);
        setHp(s.hp ?? 0);
        setTime(s.time ?? 0);
        if (started && s.running && (s.hp ?? 0) <= 0){
          await stopAndPrompt(s.time ?? 0);
        }
      }catch{}
      finally{
        id = window.setTimeout(tick, 500); // un peu moins fréquent
      }
    };
    tick();
    return ()=> { if (id) window.clearTimeout(id); };
  }, [started, stopAndPrompt]);

  // API contrôle absolu via endpoints (callbacks STABLES)
  const sendTarget = useCallback(async (x:number, y:number) => {
    await fetch(`${API}/control/target/`, {
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body: JSON.stringify({x,y})
    });
  }, []);
  const clearTarget = useCallback(async () => {
    await fetch(`${API}/control/clear_target/`, { method:"POST" });
  }, []);

  const saveScore = useCallback(async () => {
    if (!playerName.trim()) return;
    await fetch(SCORE_API, {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({ player_name: playerName.trim(), seconds: time })
    });
    setShowSave(false);
    setPlayerName("");
    setStarted(false);
  }, [playerName, time]);

  return (
    <div style={{
      minHeight:"100vh", 
      background:"linear-gradient(135deg, #000000 0%, #001100 50%, #000000 100%)",
      color:"#00ff00", 
      display:"grid", 
      gridTemplateColumns:"300px 1fr", 
      gap:24, 
      padding:24,
      fontFamily:"'Courier New', monospace",
      position:"relative"
    }}>
      {/* Effet de scanlines */}
      <div style={{
        position:"fixed",
        top:0,
        left:0,
        right:0,
        bottom:0,
        background:"repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,255,0,0.03) 2px, rgba(0,255,0,0.03) 4px)",
        pointerEvents:"none",
        zIndex:1
      }} />
      
      {/* Colonne gauche : scores / contrôles */}
      <aside style={{position:"relative", zIndex:2}}>
        <h2 style={{
          marginTop:0,
          color:"#00ff00",
          textShadow:"0 0 10px #00ff00, 0 0 20px #00ff00",
          fontSize:"24px",
          fontWeight:"bold",
          letterSpacing:"2px"
        }}>Upertale</h2>
        
        <div style={{
          background:"rgba(0,20,0,0.8)", 
          border:"2px solid #00ff00", 
          borderRadius:8, 
          padding:16, 
          marginBottom:16,
          boxShadow:"0 0 20px rgba(0,255,0,0.3), inset 0 0 20px rgba(0,255,0,0.1)",
          position:"relative"
        }}>
          {!started ? (
            <>
              <p style={{color:"#00ff00", marginBottom:16}}>Clique pour démarrer une nouvelle partie.</p>
              <button 
                onClick={startGame}
                style={{
                  background:"transparent",
                  border:"2px solid #00ff00",
                  color:"#00ff00",
                  padding:"12px 24px",
                  borderRadius:"4px",
                  cursor:"pointer",
                  fontFamily:"'Courier New', monospace",
                  fontSize:"14px",
                  fontWeight:"bold",
                  textTransform:"uppercase",
                  letterSpacing:"1px",
                  transition:"all 0.3s ease",
                  boxShadow:"0 0 10px rgba(0,255,0,0.3)"
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.background = "#00ff00";
                  e.currentTarget.style.color = "#000000";
                  e.currentTarget.style.boxShadow = "0 0 20px rgba(0,255,0,0.6)";
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.background = "transparent";
                  e.currentTarget.style.color = "#00ff00";
                  e.currentTarget.style.boxShadow = "0 0 10px rgba(0,255,0,0.3)";
                }}
              >
                Commencer
              </button>
            </>
          ) : (
            <>
              <div style={{marginBottom:12, color:"#00ff00", fontSize:"16px", fontWeight:"bold"}}>
                HP: <span style={{color:"#ff0000", textShadow:"0 0 5px #ff0000"}}>{hp}</span>
              </div>
              <div style={{marginBottom:16, color:"#00ff00", fontSize:"16px", fontWeight:"bold"}}>
                Temps: <span style={{color:"#ffff00", textShadow:"0 0 5px #ffff00"}}>
                  {Math.floor(time/60).toString().padStart(2,"0")}:{Math.floor(time%60).toString().padStart(2,"0")}
                </span>
              </div>
              <div style={{display:"flex", gap:8, flexWrap:"wrap"}}>
                {[
                  {label:"Humain", mode:"human"},
                  {label:"IA", mode:"ai"},
                  {label:"Remote", mode:"remote"}
                ].map(({label, mode}) => (
                  <button 
                    key={mode}
                    onClick={()=>fetch(`${API}/control/mode/`, {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({mode})})}
                    style={{
                      background:"transparent",
                      border:"1px solid #00ff00",
                      color:"#00ff00",
                      padding:"8px 12px",
                      borderRadius:"4px",
                      cursor:"pointer",
                      fontFamily:"'Courier New', monospace",
                      fontSize:"12px",
                      fontWeight:"bold",
                      textTransform:"uppercase",
                      letterSpacing:"0.5px",
                      transition:"all 0.3s ease",
                      boxShadow:"0 0 5px rgba(0,255,0,0.2)"
                    }}
                    onMouseOver={(e) => {
                      e.currentTarget.style.background = "#00ff00";
                      e.currentTarget.style.color = "#000000";
                      e.currentTarget.style.boxShadow = "0 0 10px rgba(0,255,0,0.4)";
                    }}
                    onMouseOut={(e) => {
                      e.currentTarget.style.background = "transparent";
                      e.currentTarget.style.color = "#00ff00";
                      e.currentTarget.style.boxShadow = "0 0 5px rgba(0,255,0,0.2)";
                    }}
                  >
                    {label}
                  </button>
                ))}
                <button 
                  onClick={()=>stopAndPrompt(time)} 
                  style={{
                    marginLeft:"auto",
                    background:"transparent",
                    border:"1px solid #ff0000",
                    color:"#ff0000",
                    padding:"8px 12px",
                    borderRadius:"4px",
                    cursor:"pointer",
                    fontFamily:"'Courier New', monospace",
                    fontSize:"12px",
                    fontWeight:"bold",
                    textTransform:"uppercase",
                    letterSpacing:"0.5px",
                    transition:"all 0.3s ease",
                    boxShadow:"0 0 5px rgba(255,0,0,0.2)"
                  }}
                  onMouseOver={(e) => {
                    e.currentTarget.style.background = "#ff0000";
                    e.currentTarget.style.color = "#000000";
                    e.currentTarget.style.boxShadow = "0 0 10px rgba(255,0,0,0.4)";
                  }}
                  onMouseOut={(e) => {
                    e.currentTarget.style.background = "transparent";
                    e.currentTarget.style.color = "#ff0000";
                    e.currentTarget.style.boxShadow = "0 0 5px rgba(255,0,0,0.2)";
                  }}
                >
                  Arrêter
                </button>
              </div>
            </>
          )}
        </div>

        {/* Leaderboard */}
        <div style={{
          background:"rgba(0,20,0,0.8)", 
          border:"2px solid #00ff00", 
          borderRadius:8, 
          padding:16,
          boxShadow:"0 0 20px rgba(0,255,0,0.3), inset 0 0 20px rgba(0,255,0,0.1)"
        }}>
          <h3 style={{
            marginTop:0, 
            color:"#00ff00",
            textShadow:"0 0 10px #00ff00",
            fontSize:"18px",
            fontWeight:"bold",
            letterSpacing:"1px"
          }}>
            Meilleurs scores
          </h3>
          <p style={{color:"#00ff00", opacity:0.7, fontStyle:"italic"}}>À venir…</p>
        </div>
      </aside>

      {/* Zone de jeu centrée */}
      <main style={{
        display:"grid", 
        placeItems:"center",
        position:"relative",
        zIndex:2
      }}>
        <div style={{
          border:"3px solid #00ff00",
          borderRadius:8,
          padding:8,
          boxShadow:"0 0 30px rgba(0,255,0,0.5), inset 0 0 30px rgba(0,255,0,0.1)",
          background:"rgba(0,20,0,0.3)"
        }}>
          <StreamImage
            src={`${API}/stream/mjpeg/`}
            onDown={(x,y)=> started ? sendTarget(x,y) : void 0}
            onMove={(x,y)=> started ? sendTarget(x,y) : void 0}
            onUp={()=> started ? clearTarget() : void 0}
          />
        </div>
      </main>

      {showSave && (
        <div style={{
          position:"fixed", 
          inset:0, 
          background:"rgba(0,0,0,0.8)",
          display:"flex", 
          alignItems:"center", 
          justifyContent:"center",
          zIndex:1000
        }}>
          <div style={{
            background:"rgba(0,20,0,0.95)", 
            color:"#00ff00", 
            padding:24, 
            borderRadius:12, 
            minWidth:400,
            border:"2px solid #00ff00",
            boxShadow:"0 0 30px rgba(0,255,0,0.5), inset 0 0 30px rgba(0,255,0,0.1)",
            fontFamily:"'Courier New', monospace"
          }}>
            <h3 style={{
              marginTop:0,
              color:"#ff0000",
              textShadow:"0 0 10px #ff0000",
              fontSize:"24px",
              fontWeight:"bold",
              letterSpacing:"2px",
              textAlign:"center"
            }}>
              GAME OVER
            </h3>
            <p style={{
              color:"#00ff00",
              fontSize:"16px",
              textAlign:"center",
              marginBottom:20
            }}>
              Temps survie : <span style={{color:"#ffff00", textShadow:"0 0 5px #ffff00"}}>
                {Math.floor(time/60).toString().padStart(2,"0")}:{Math.floor(time%60).toString().padStart(2,"0")}
              </span>
            </p>
            <label style={{display:"block", marginBottom:16, color:"#00ff00", fontSize:"14px", fontWeight:"bold"}}>
              Ton nom :
              <input 
                value={playerName} 
                onChange={e=>setPlayerName(e.target.value)} 
                style={{
                  width:"100%",
                  marginTop:8,
                  padding:"12px",
                  background:"rgba(0,0,0,0.5)",
                  border:"2px solid #00ff00",
                  borderRadius:"4px",
                  color:"#00ff00",
                  fontFamily:"'Courier New', monospace",
                  fontSize:"14px",
                  outline:"none",
                  boxShadow:"0 0 10px rgba(0,255,0,0.3)"
                }}
                placeholder="Entrez votre nom..."
              />
            </label>
            <div style={{display:"flex", gap:12, justifyContent:"flex-end"}}>
              <button 
                onClick={()=>{ setShowSave(false); setStarted(false); }}
                style={{
                  background:"transparent",
                  border:"2px solid #ff0000",
                  color:"#ff0000",
                  padding:"12px 20px",
                  borderRadius:"4px",
                  cursor:"pointer",
                  fontFamily:"'Courier New', monospace",
                  fontSize:"14px",
                  fontWeight:"bold",
                  textTransform:"uppercase",
                  letterSpacing:"1px",
                  transition:"all 0.3s ease",
                  boxShadow:"0 0 10px rgba(255,0,0,0.3)"
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.background = "#ff0000";
                  e.currentTarget.style.color = "#000000";
                  e.currentTarget.style.boxShadow = "0 0 20px rgba(255,0,0,0.6)";
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.background = "transparent";
                  e.currentTarget.style.color = "#ff0000";
                  e.currentTarget.style.boxShadow = "0 0 10px rgba(255,0,0,0.3)";
                }}
              >
                Annuler
              </button>
              <button 
                onClick={saveScore}
                style={{
                  background:"transparent",
                  border:"2px solid #00ff00",
                  color:"#00ff00",
                  padding:"12px 20px",
                  borderRadius:"4px",
                  cursor:"pointer",
                  fontFamily:"'Courier New', monospace",
                  fontSize:"14px",
                  fontWeight:"bold",
                  textTransform:"uppercase",
                  letterSpacing:"1px",
                  transition:"all 0.3s ease",
                  boxShadow:"0 0 10px rgba(0,255,0,0.3)"
                }}
                onMouseOver={(e) => {
                  e.currentTarget.style.background = "#00ff00";
                  e.currentTarget.style.color = "#000000";
                  e.currentTarget.style.boxShadow = "0 0 20px rgba(0,255,0,0.6)";
                }}
                onMouseOut={(e) => {
                  e.currentTarget.style.background = "transparent";
                  e.currentTarget.style.color = "#00ff00";
                  e.currentTarget.style.boxShadow = "0 0 10px rgba(0,255,0,0.3)";
                }}
              >
                Enregistrer
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

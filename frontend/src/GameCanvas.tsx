import { useEffect, useRef, useState } from "react";
import { getDirectorConfig, getSeed, postScore } from "./api";

const W=480,H=360, BOX={x:80,y:60,w:W-160,h:H-120};

export default function GameCanvas(){
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [cfg,setCfg] = useState<any>(null);
  const [seed,setSeed]= useState<number>(0);
  const [running,setRunning]= useState(false);

  useEffect(()=>{ (async()=>{
    setCfg(await getDirectorConfig());
    setSeed(await getSeed());
  })(); },[]);

  useEffect(()=>{
    if(!running || !cfg) return;
    const cv = canvasRef.current!, ctx = cv.getContext("2d")!;
    let last=performance.now(), time=0, hp=5, hits=0;
    let px=BOX.x+BOX.w/2, py=BOX.y+BOX.h/2, r=8;
    let sev = cfg.severity_min ?? 0.05;
    let spawnTimer = 0;
    const enemies:any[]=[];

    const onMove=(e:MouseEvent)=>{
      const b = cv.getBoundingClientRect();
      const x = e.clientX - b.left, y = e.clientY - b.top;
      px = Math.max(BOX.x+r, Math.min(BOX.x+BOX.w-r, x));
      py = Math.max(BOX.y+r, Math.min(BOX.y+BOX.h-r, y));
    };
    cv.addEventListener("mousemove", onMove);

    const loop=(t:number)=>{
      const dt=(t-last)/1000; last=t; time+=dt; spawnTimer+=dt;

      // ramp de sévérité “director simple”
      sev = Math.min(1, sev + (cfg.severity_growth_per_s ?? 0.08)*dt);

      // spawn idiot: densité augmente avec sev
      if (spawnTimer >= (cfg.spawn_interval ?? 0.9)) {
        spawnTimer = 0;
        const n = sev < 0.3 ? 3 : sev < 0.6 ? 5 : 7;
        for (let i=0;i<n;i++){
          enemies.push({x:BOX.x-10, y:BOX.y+Math.random()*BOX.h, vx:80+80*Math.random(), r:5});
        }
      }

      // update + collisions cercle-cercle
      for (const e of enemies){ e.x += e.vx*dt; }
      for (const e of enemies){
        const dx=e.x-px, dy=e.y-py;
        if (dx*dx+dy*dy <= (e.r+r)*(e.r+r)){
          hits++; hp=Math.max(0, hp-1);
          // drop de sévérité au hit
          sev = Math.max(cfg.severity_min ?? 0.05, sev - (cfg.severity_hit_drop ?? 0.35));
          // petit knockback visuel
          e.x -= 10;
        }
      }

      // render
      ctx.fillStyle="#101014"; ctx.fillRect(0,0,W,H);
      ctx.strokeStyle="#505064"; ctx.strokeRect(BOX.x,BOX.y,BOX.w,BOX.h);
      enemies.forEach(e=>{ ctx.fillStyle="#E6C85A"; ctx.beginPath(); ctx.arc(e.x,e.y,e.r,0,Math.PI*2); ctx.fill(); });
      // joueur
      ctx.fillStyle="#B4F0FF"; ctx.beginPath(); ctx.arc(px,py,r,0,Math.PI*2); ctx.fill();

      // HUD
      const sevColor = sev<0.30? "#50DC78" : sev<0.60? "#E6D25A" : "#E65050";
      ctx.fillStyle="#E6E6E6"; ctx.font="14px sans-serif";
      ctx.fillText(`HP: ${hp}`,10,18);
      ctx.fillText(`${Math.floor(time/60).toString().padStart(2,"0")}:${Math.floor(time%60).toString().padStart(2,"0")}`, W-60, 18);
      ctx.fillStyle=sevColor; ctx.fillText(`SEV ${sev.toFixed(2)}`, W-120, 34);

      // fin de partie
      if (hp<=0 || time>=60){
        postScore({player_id:"guest", seconds_survived: time, hits_taken: hits, seed}).catch(()=>{});
        setRunning(false);
        cv.removeEventListener("mousemove", onMove);
        return;
      }
      requestAnimationFrame(loop);
    };
    requestAnimationFrame((t)=>{ last=t; loop(t); });

    return ()=> canvasRef.current?.removeEventListener("mousemove", onMove);
  },[running, cfg, seed]);

  return (
    <div style={{display:"grid",gap:12}}>
      <canvas ref={canvasRef} width={W} height={H} style={{border:"1px solid #333", background:"#0E0E12"}}/>
      <button onClick={()=>setRunning(true)} disabled={running || !cfg}>Jouer</button>
    </div>
  );
}

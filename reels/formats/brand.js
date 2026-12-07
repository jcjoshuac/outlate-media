// Shared Out Late brand helpers for Reel formats (1080x1920 canvas, 30fps).
// Safe zones: keep key text between y=260 and y=1560 and x 80..1000 (IG UI covers the top bar, bottom caption and right-hand buttons).
const C = { carbon:'#141414', lime:'#D4FF3A', orange:'#FF6A2B', bone:'#F2EFE8', muted:'#A39F96', soft:'#CFCBC2', seg1:'#1D1D1D', seg2:'#272727', line:'#2B2B2B' };
const cv = document.getElementById('c'), x = cv.getContext('2d');
const CFG = window.CFG || {};
const BPM = CFG.bpm || 120;
function ease(p){ p=Math.max(0,Math.min(1,p)); return 1-Math.pow(1-p,3); }
function easeIO(p){ p=Math.max(0,Math.min(1,p)); return p<.5 ? 4*p*p*p : 1-Math.pow(-2*p+2,3)/2; }
function txt(s, X, Y, font, col, align='left'){ x.font=font; x.fillStyle=col; x.textAlign=align; x.fillText(s, X, Y); }
function fit(s, base, maxW, family, weight=''){ let f=base; const set=()=>x.font=`${weight} ${f}px ${family}`.trim(); set(); while (x.measureText(s).width>maxW && f>24){ f-=2; set(); } return f; }
function pulseAt(t){ return Math.exp(-((t*BPM/60)%1)*6); }
function bg(t, cy=1240){
  x.fillStyle=C.carbon; x.fillRect(0,0,1080,1920);
  const pl=pulseAt(t); x.strokeStyle='#222'; x.lineWidth=2;
  for (const r of [360,460,560]) { x.beginPath(); x.arc(540,cy,r+pl*6,0,2*Math.PI); x.stroke(); }
}
// header + disclaimer line, always visible from frame 1
function header(){
  txt('OUT LATE', 80, 312, '34px AB', C.bone);
  x.fillStyle=C.lime; x.beginPath(); x.arc(80+x.measureText('OUT LATE').width+20, 300, 7, 0, 2*Math.PI); x.fill();
  txt('@outlate.sg', 1000, 312, '500 26px Plex', C.muted, 'right');
  if (CFG.footer) txt(CFG.footer, 80, 356, '500 24px Plex', C.muted);
}
// big two-line title; '*word*' = lime. pop-in scale from local time lt (pass 1 to show fully)
function bigTitle(lines, lt, y0=478, size=124, step=126){
  const pop=Math.min(1, lt/0.18), sc=0.9+0.1*ease(pop);
  x.save(); x.globalAlpha=Math.min(1, lt/0.08);
  lines.forEach((ln,i)=>{ const em=ln.startsWith('*'); const s=ln.replace(/\*/g,''); const f=fit(s,size,920,'AB');
    x.save(); x.translate(80, y0+i*step); x.scale(sc,sc); x.font=`${f}px AB`; x.fillStyle=em?C.lime:C.bone; x.textAlign='left'; x.fillText(s,0,0); x.restore(); });
  x.restore();
}
function wrap(s, maxW, font){ x.font=font; const w=s.split(' '); const out=[]; let cur='';
  for (const word of w){ const tt=cur?cur+' '+word:word; if (x.measureText(tt).width>maxW && cur){ out.push(cur); cur=word; } else cur=tt; } if (cur) out.push(cur); return out; }
function rrect(X,Y,W,H,r){ x.beginPath(); x.moveTo(X+r,Y); x.arcTo(X+W,Y,X+W,Y+H,r); x.arcTo(X+W,Y+H,X,Y+H,r); x.arcTo(X,Y+H,X,Y,r); x.arcTo(X,Y,X+W,Y,r); x.closePath(); }
function fontsReady(){ return Promise.all(['34px AB','800 30px Archivo','600 30px Archivo','700 30px Plex','500 30px Plex'].map(f=>document.fonts.load(f))); }

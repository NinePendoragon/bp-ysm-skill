"""A four-second ear track shared by all body clips and both viewers."""

import json

import motion as m
import numpy as np


def overlay(fox):
    names = m.names if fox else {b["name"]: j for j, b in enumerate(m.bones)}
    ids = [names[s + ("_ear" if fox else "Ear")] for s in ("Left", "Right")]

    def transforms(t):
        if fox:
            return m.source("idle", 0, t)[ids]
        a = np.repeat(np.eye(4)[None], 2, axis=0)
        a[:, :3] = m.pose("idle", 0, t)[ids]
        return a

    period = m.duration("pre_parallel0")
    neutral = np.linalg.inv(transforms(-1))
    frames = []
    for k in range(round(period * 48)):
        a = neutral @ transforms(k / 48)
        frames.append(
            None
            if np.allclose(a, np.eye(4))
            else a[:, :3].reshape(24).round(7).tolist()
        )
    return dict(ids=ids, period=period, frames=frames)


def inject(html, pairs):
    return html.replace(
        "<script>", "<script>\nconst ears=" + json.dumps(pairs) + ";\n" + javascript, 1
    )


javascript = """
let elapsedLoops=0;
function advancePhase(dt){
 phase+=dt;
 if(phase>=1){elapsedLoops+=Math.floor(phase);phase%=1}
}
function twitch(dst,layer,duration){
 const n=layer.frames.length;
 const key=(((elapsedLoops+phase)*duration)%layer.period)/layer.period*n;
 const i=Math.floor(key),t=key-i,a=layer.frames[i%n],b=layer.frames[(i+1)%n];
 if(!a&&!b)return;
 const identity=[1,0,0,0,0,1,0,0,0,0,1,0];
 layer.ids.forEach((bone,side)=>{
  const mat=[];
  for(let j=0;j<12;j++){
   const k=side*12+j;
   mat.push((1-t)*(a?a[k]:identity[j])+t*(b?b[k]:identity[j]));
  }
  for(let r=bone*12;r<bone*12+12;r+=4){
   const x=dst[r],y=dst[r+1],z=dst[r+2];
   for(let j=0;j<4;j++)dst[r+j]=x*mat[j]+y*mat[j+4]+z*mat[j+8]+(j===3?dst[r+3]:0);
  }
 });
}
"""

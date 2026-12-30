(()=>{const out={};
// the picture that "Save picture" would write, without the box that asks where
const own=HTMLCanvasElement.prototype.toBlob;let c;HTMLCanvasElement.prototype.toBlob=function(){c=this};
const g=document.getElementById('gl').getContext('webgl2');const e0=g.getError();document.getElementById('png').click();out.errors=[e0,g.getError()];HTMLCanvasElement.prototype.toBlob=own;
const d=c.getContext('2d').getImageData(0,0,c.width,c.height-100).data,n=new Set;for(let i=0;i<d.length;i+=4)n.add(d[i]<<16|d[i+1]<<8|d[i+2]);out.colours=n.size;out.size=[c.width,c.height];window._png=c.toDataURL();
const x=g.getExtension('WEBGL_debug_renderer_info');out.card=g.getParameter(x?x.UNMASKED_RENDERER_WEBGL:g.RENDERER);out.samples=g.getParameter(g.SAMPLES);out.lost=g.isContextLost();
return JSON.stringify(out)})()

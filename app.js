
const $ = s => document.querySelector(s);
let sessionId = null;
const toast = msg => { const el=$("#toast"); el.textContent=msg; el.classList.add("show"); setTimeout(()=>el.classList.remove("show"),2600); };
async function api(path, opts={}) {
  const r=await fetch(path,{headers:{"Content-Type":"application/json"},...opts});
  const d=await r.json().catch(()=>({}));
  if(!r.ok) throw new Error(d.detail||"Request failed");
  return d;
}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function bubble(role,text){const el=document.createElement("div");el.className="bubble "+role;el.textContent=text;$("#chatLog").append(el);el.scrollIntoView({block:"nearest"});}
async function boot(){
 try{await api("/api/health");$("#healthText").textContent="Backend connected";$(".dot").style.background="#72d995";}catch{$("#healthText").textContent="Backend unavailable";}
 try{const c=await api("/api/config");$("#providerPill").textContent=c.provider_configured?`Provider: ${c.model}`:"Provider not configured";}catch{}
 loadAgents();loadSkills();loadTools();loadMemories();loadMcp();
}
function go(page){
 document.querySelectorAll(".page").forEach(x=>x.classList.remove("active"));
 $("#page-"+page).classList.add("active");
 document.querySelectorAll(".nav").forEach(x=>x.classList.toggle("active",x.dataset.page===page));
 const names={chat:"AI Assistant",agents:"Multi-Agent",memory:"Memory",skills:"Skills Hub",tools:"Tools Center",mcp:"MCP Connections"};
 $("#pageTitle").textContent=names[page];$("#pageSub").textContent="THUDUNA AI workspace";
 $("#sidebar").classList.remove("open");
}
document.querySelectorAll(".nav").forEach(b=>b.addEventListener("click",()=>go(b.dataset.page)));
$("#menuBtn").onclick=()=>$("#sidebar").classList.toggle("open");
$("#newChat").onclick=()=>{sessionId=null;$("#chatLog").innerHTML="";go("chat");};
document.querySelectorAll(".suggest").forEach(b=>b.onclick=()=>{$("#message").value=b.dataset.prompt;$("#message").focus();});
$("#chatForm").onsubmit=async e=>{
 e.preventDefault();const msg=$("#message").value.trim();if(!msg)return;
 bubble("user",msg);$("#message").value="";
 const btn=$("#chatForm button");btn.disabled=true;btn.textContent="…";
 try{const d=await api("/api/chat",{method:"POST",body:JSON.stringify({message:msg,session_id:sessionId})});sessionId=d.session_id;bubble("assistant",d.answer);}
 catch(err){bubble("assistant","Không thể gửi yêu cầu: "+err.message);}
 finally{btn.disabled=false;btn.textContent="↑";}
};
async function loadAgents(){try{const a=await api("/api/agents");$("#agentsList").innerHTML=a.map(x=>`<article class="card"><h3>${esc(x.name)}</h3><p>${esc(x.role)}</p><span class="status">${esc(x.status)}</span></article>`).join("");}catch{}}
async function loadSkills(){try{const a=await api("/api/skills");$("#skillsList").innerHTML=a.map(x=>`<article class="card"><h3>${esc(x.name)}</h3><p>${esc(x.description)}</p><span class="status">${esc(x.status)}</span></article>`).join("");}catch{}}
async function loadTools(){try{const a=await api("/api/tools");$("#toolsList").innerHTML=a.map(x=>`<article class="card"><h3>${esc(x.name)}</h3><p>${esc(x.group)}</p><span class="status">${esc(x.status)}</span></article>`).join("");}catch{}}
async function loadMemories(){try{const a=await api("/api/memories");$("#memoryList").innerHTML=a.map(x=>`<div class="item"><div><b>${esc(x.content)}</b><p>${esc(x.tags||"No tags")} · ${esc(x.created_at)}</p></div><button data-id="${x.id}">Delete</button></div>`).join("")||'<p>No memories saved.</p>';document.querySelectorAll("#memoryList button").forEach(b=>b.onclick=async()=>{await api("/api/memories/"+b.dataset.id,{method:"DELETE"});loadMemories();});}catch{}}
$("#memoryForm").onsubmit=async e=>{e.preventDefault();try{await api("/api/memories",{method:"POST",body:JSON.stringify({content:$("#memoryText").value,tags:$("#memoryTags").value})});$("#memoryText").value="";$("#memoryTags").value="";loadMemories();toast("Memory saved");}catch(err){toast(err.message);}};
async function loadMcp(){try{const a=await api("/api/mcp");$("#mcpList").innerHTML=a.map(x=>`<div class="item"><div><b>${esc(x.name)}</b><p>${esc(x.endpoint)}</p></div><span class="status">Registered · disabled</span></div>`).join("")||"<p>No MCP servers registered.</p>";}catch{}}
$("#mcpForm").onsubmit=async e=>{e.preventDefault();try{await api("/api/mcp",{method:"POST",body:JSON.stringify({name:$("#mcpName").value,endpoint:$("#mcpEndpoint").value})});$("#mcpName").value="";$("#mcpEndpoint").value="";loadMcp();toast("MCP endpoint registered (not connected)");}catch(err){toast(err.message);}};
boot();

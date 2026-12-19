const $=id=>document.getElementById(id);
let activeTab="url";
document.querySelectorAll(".tab").forEach(btn=>btn.addEventListener("click",()=>{
 document.querySelectorAll(".tab").forEach(x=>x.classList.remove("active"));btn.classList.add("active");
 activeTab=btn.dataset.tab;$("urlPane").classList.toggle("hidden",activeTab!=="url");$("uploadPane").classList.toggle("hidden",activeTab!=="upload");
}));
function getVideoId(raw){
 try{const u=new URL(raw);if(u.hostname.includes("youtu.be"))return u.pathname.slice(1);if(u.hostname.includes("youtube.com"))return u.searchParams.get("v")||u.pathname.split("/").filter(Boolean).pop();}catch{}return null;
}
$("previewBtn").onclick=()=>{const id=getVideoId($("ytUrl").value.trim());if(!id){$("status").textContent="Please enter a valid YouTube link.";return;} $("preview").classList.remove("empty");$("preview").innerHTML=`<iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}" title="YouTube preview" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>`;$("status").textContent="Preview loaded. Upload an authorized video file below to export.";};
$("videoFile").onchange=()=>{$("fileName").textContent=$("videoFile").files[0]?.name||"No file selected yet.";};
$("drop").addEventListener("dragover",e=>{e.preventDefault();$("drop").style.borderColor="#4fe0d0";});
$("drop").addEventListener("dragleave",()=>{$("drop").style.borderColor="#536484";});
$("drop").addEventListener("drop",e=>{e.preventDefault();const f=e.dataTransfer.files[0];if(f){const dt=new DataTransfer();dt.items.add(f);$("videoFile").files=dt.files;$("fileName").textContent=f.name;}});
$("exportBtn").onclick=async()=>{
 const file=$("videoFile").files[0];if(!file){$("status").textContent="Please choose a video file in the Upload video tab.";return;}
 const start=$("start").value.trim(),end=$("end").value.trim();if(!start||!end){$("status").textContent="Enter both start and end times.";return;}
 const form=new FormData();form.append("file",file);form.append("start",start);form.append("end",end);form.append("resolution",$("resolution").value);
 const btn=$("exportBtn");btn.disabled=true;$("status").textContent="Uploading and processing… please keep this tab open.";
 try{const res=await fetch("/api/cut",{method:"POST",body:form});const data=await res.json();if(!res.ok)throw new Error(data.detail||"Export failed");$("status").innerHTML=`Your clip is ready. <a href="${data.download_url}">Download MP4</a>`;}
 catch(err){$("status").textContent=err.message||"Something went wrong.";}finally{btn.disabled=false;}
};

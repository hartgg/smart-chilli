// กล้องบันทึกเวลาที่กดชัตเตอร์; ไฟล์เดิมต้องระบุเวลาถ่ายเองถ้าทราบ
(() => {
  const $ = id => document.getElementById(id);
  const video = $("cam"), canvas = $("snap"), msg = $("msg");
  let stream = null, selected = null, cameraTime = null;
  function notify(text) { msg.textContent = text; msg.hidden = false; }
  function stop() { if(stream) stream.getTracks().forEach(t => t.stop()); stream = null; }
  function review() { video.hidden = true; canvas.hidden = false; $("send").hidden = false; $("retake").hidden = false; $("shoot").hidden = true; }
  $("start").onclick = async () => {
    try {
      stop();
      stream = await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:"environment"}},audio:false});
      video.srcObject = stream; video.hidden = false; canvas.hidden = true;
      $("shoot").hidden = false; $("send").hidden = true; msg.hidden = true;
    } catch(e) { notify("เปิดกล้องไม่ได้ กรุณาอนุญาตกล้องหรือเลือกไฟล์ภาพแทน"); }
  };
  $("shoot").onclick = () => {
    if (!video.videoWidth) return notify("กล้องยังไม่พร้อม กรุณารอสักครู่");
    canvas.width = video.videoWidth; canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video,0,0);
    cameraTime = new Date().toISOString();
    canvas.toBlob(blob => { selected = blob; $("captured").disabled = true; review(); stop(); },"image/jpeg",.95);
  };
  $("file").onchange = async () => {
    const file = $("file").files[0]; if (!file) return;
    selected = null; $("send").hidden = true;
    if(file.size > 20*1024*1024) return notify("ภาพต้องไม่เกิน 20 MB");
    const url = URL.createObjectURL(file), img = new Image();
    try {
      img.src = url; await img.decode();
      if(img.naturalWidth*img.naturalHeight > 25000000) throw new Error();
      const scale = Math.min(1,1280/Math.max(img.naturalWidth,img.naturalHeight));
      canvas.width = Math.round(img.naturalWidth*scale); canvas.height = Math.round(img.naturalHeight*scale);
      canvas.getContext("2d").drawImage(img,0,0,canvas.width,canvas.height);
      selected = file; cameraTime = null; $("captured").disabled = false; $("captured").value = "";
      stop(); review(); msg.hidden = true;
    } catch(e) { notify("เปิดภาพไม่ได้ หรือภาพใหญ่เกิน 25 ล้านพิกเซล"); }
    finally { URL.revokeObjectURL(url); }
  };
  $("retake").onclick = () => $("start").click();
  $("send").onclick = async () => {
    if(!selected) return notify("กรุณาถ่ายหรือเลือกภาพก่อน");
    const controls = [...document.querySelectorAll("button,input,select")];
    const prior = controls.map(c=>c.disabled); controls.forEach(c=>c.disabled=true);
    notify("กำลังวิเคราะห์ด้วย MobileNetV2...");
    try {
      const fd = new FormData(); fd.append("image",selected,"leaf.jpg");
      fd.append("zone",$("zone").value);
      fd.append("image_source",cameraTime ? "camera" : $("source").value);
      const taken = cameraTime || ($("captured").value ? new Date($("captured").value).toISOString() : "");
      fd.append("captured_at",taken);
      const response = await fetch("/diagnose",{method:"POST",body:fd});
      if(!response.ok) { const data = await response.json(); throw new Error(typeof data.detail === "string" ? data.detail : "ข้อมูลไม่ถูกต้อง"); }
      window.location.assign(response.url);
    } catch(e) { notify(e.message || "ส่งภาพไม่สำเร็จ กรุณาลองใหม่"); controls.forEach((c,i)=>c.disabled=prior[i]); }
  };
  window.addEventListener("pagehide",stop);
  video.hidden = true;
  notify("เลือกไฟล์ภาพ หรือกดเปิดกล้องเพื่อเริ่มตรวจ");
})();

(() => {
  const $ = id => document.getElementById(id);
  const fields = [["temperature","อุณหภูมิ (°C)","#c16b2f"],["humidity","ความชื้นอากาศ (% RH)","#387d9a"],["soil_index","ดัชนีความชื้นดิน (0–100)","#438557"]];
  const format = value => new Date(value).toLocaleString("th-TH",{timeZone:"Asia/Bangkok",hour12:false});
  let busy = false, controller = null;
  function clear() { fields.forEach(([key]) => $(key).textContent = "—"); $("weather-charts").replaceChildren(); $("weather-time").textContent = "ยังไม่มีข้อมูลล่าสุด"; }
  function charts(rows) {
    $("weather-charts").replaceChildren();
    fields.forEach(([key,label,color]) => {
      const values = rows.map(row => row[key]), lo = Math.floor(Math.min(...values)-1), hi = Math.ceil(Math.max(...values)+1);
      const points = values.map((v,i) => `${28+i/(values.length-1)*230},${105-(v-lo)/(hi-lo)*80}`).join(" ");
      const figure = document.createElement("figure");
      figure.innerHTML = `<figcaption>${label}</figcaption><svg viewBox="0 0 280 140" role="img" aria-label="กราฟจำลอง ${label}"><path d="M28 20V108H265" fill="none" stroke="#a7b7aa"/><polyline points="${points}" fill="none" stroke="${color}" stroke-width="3"/><text x="0" y="25" font-size="12" fill="currentColor">${hi}</text><text x="0" y="108" font-size="12" fill="currentColor">${lo}</text><text x="28" y="132" font-size="12" fill="currentColor">2 ชั่วโมงก่อน</text><text x="210" y="132" font-size="12" fill="currentColor">ล่าสุด</text></svg>`;
      $("weather-charts").append(figure);
    });
  }
  async function update() {
    if(busy) return;
    busy = true; $("refresh-weather").disabled = true;
    const mode = $("environment-mode").value;
    controller = new AbortController(); const timeout = setTimeout(()=>controller.abort(),8000);
    try {
      const response = await fetch(`/api/environment?zone=1&mode=${mode}`,{cache:"no-store",signal:controller.signal});
      if(!response.ok) throw new Error();
      const data = await response.json();
      if(mode !== $("environment-mode").value) return;
      $("weather-status").classList.remove("weather-error");
      if(!data.latest) {
        clear(); $("weather-status").textContent = "ยังไม่ได้เชื่อมต่อเซนเซอร์จริง — ไม่มีค่าที่วัดจากแปลง";
        $("chart-note").textContent = "กราฟจะแสดงเมื่อระบบรับข้อมูลเซนเซอร์จริงได้"; return;
      }
      fields.forEach(([key]) => $(key).textContent = data.latest[key].toFixed(1));
      const age = (Date.now()-new Date(data.latest.measured_at))/60000;
      $("weather-status").textContent = age > 10 ? "ข้อมูลจำลองเก่าเกิน 10 นาที กรุณาตรวจการเชื่อมต่อและเวลาเครื่อง" : "● โหมดสาธิต · ค่าทั้งหมดเป็นข้อมูลจำลอง ไม่ใช่สภาพอากาศจริง";
      if(age > 10) $("weather-status").classList.add("weather-error");
      $("weather-time").textContent = `เวลาข้อมูล: ${format(data.latest.measured_at)} · ตรวจสอบล่าสุด: ${format(data.server_time)} (เวลาไทย)`;
      $("chart-note").textContent = "ประวัติจำลองจากสูตรตัวอย่าง ไม่ใช่ข้อมูลที่เก็บจริง · แต่ละกราฟใช้สเกลแยกกัน";
      charts(data.history);
    } catch(error) {
      if(mode !== $("environment-mode").value) return;
      clear(); $("weather-status").textContent = "เชื่อมต่อเซิร์ฟเวอร์ไม่ได้ — จะลองใหม่อัตโนมัติ หรือกดอัปเดตตอนนี้";
      $("weather-status").classList.add("weather-error"); $("chart-note").textContent = "ไม่สามารถโหลดกราฟได้";
    } finally { clearTimeout(timeout); busy = false; $("refresh-weather").disabled = false; if(mode !== $("environment-mode").value) update(); }
  }
  $("environment-mode").onchange = () => { clear(); $("weather-status").textContent = "กำลังเปลี่ยนแหล่งข้อมูล…"; if(controller) controller.abort(); update(); };
  $("refresh-weather").onclick = update;
  const timer = setInterval(()=>{ if(!document.hidden) update(); },10000);
  document.addEventListener("visibilitychange",()=>{ if(!document.hidden) update(); });
  window.addEventListener("pagehide",()=>{ clearInterval(timer); if(controller) controller.abort(); });
  update();
})();

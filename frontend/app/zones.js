"use client";
import {createContext,useContext,useEffect,useState} from 'react';
const Context=createContext(null);
export function ZoneProvider({children}){
 const [zones,setZones]=useState([]),[zone,setZone]=useState('1'),[error,setError]=useState('');
 async function reload(){try{const r=await fetch('/api/zones',{cache:'no-store'});if(!r.ok)throw Error('โหลดโซนไม่สำเร็จ');const list=await r.json();setZones(list);setZone(old=>list.includes(old)?old:list[0]||'1');setError('');}catch(e){setError(e.message);}}
 useEffect(()=>{reload();},[]);
 async function add(name){const r=await fetch('/api/zones',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name})});const d=await r.json();if(!r.ok)throw Error(typeof d.detail==='string'?d.detail:'เพิ่มโซนไม่สำเร็จ');setZones(old=>[...new Set([...old,d.zone])].sort());setZone(d.zone);}
 return <Context.Provider value={{zones,zone,setZone,error,reload,add}}>{children}</Context.Provider>;
}
export const useZones=()=>useContext(Context);
export default function ZoneControl({allowCreate=false}){
 const {zones,zone,setZone,error,reload,add}=useZones();const [open,setOpen]=useState(false),[name,setName]=useState(''),[busy,setBusy]=useState(false),[message,setMessage]=useState('');
 async function submit(e){e.preventDefault();setBusy(true);setMessage('');try{await add(name.trim());setName('');setOpen(false);setMessage('เพิ่มโซนแล้ว');}catch(e){setMessage(e.message||'เชื่อมต่อไม่ได้ กรุณาลองใหม่');}finally{setBusy(false);}}
 return <section className="zone-control" aria-label="จัดการโซน"><div className="zone-toolbar"><label className="field">โซน<select value={zone} disabled={!zones.length||busy} onChange={e=>setZone(e.target.value)}>{zones.map(z=><option key={z} value={z}>โซน {z}</option>)}</select></label>{allowCreate&&<button type="button" className="btn" onClick={()=>{setOpen(!open);setMessage('');}} disabled={busy} aria-expanded={open}>เพิ่มโซน</button>}</div>{error&&<p role="alert">{error} <button className="btn" onClick={reload}>ลองใหม่</button></p>}{allowCreate&&open&&<form className="zone-create" onSubmit={submit}><label className="field">ชื่อหรือหมายเลขโซน<input autoFocus required maxLength={40} value={name} disabled={busy} onChange={e=>setName(e.target.value)} placeholder="เช่น 2 หรือ แปลงเหนือ"/><small>กรอกชื่อโดยไม่ต้องเติมคำว่าโซน</small></label><div className="actions"><button className="btn btn-primary" disabled={busy||!name.trim()}>{busy?'กำลังบันทึก…':'บันทึกโซน'}</button><button type="button" className="btn" disabled={busy} onClick={()=>setOpen(false)}>ยกเลิก</button></div></form>}{message&&<p role="status">{message}</p>}</section>;
}

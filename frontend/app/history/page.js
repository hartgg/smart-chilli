'use client';
import {useState} from 'react';
import {Rows,useData,Status} from '../shared';
function ZoneHistory({zone}){
 const state=useData(`/api/diagnoses?zone=${encodeURIComponent(zone)}`);
 return <section className="panel"><div className="panel-head"><h2>โซน {zone}</h2><span className="muted">ล่าสุดไม่เกิน 100 รายการ</span></div>{state.data?<Rows rows={state.data.filter(row=>String(row.zone)===zone)}/>:<Status {...state}/>}</section>;
}
export default function History(){
 const zones=useData('/api/zones');const [selected,setSelected]=useState(null);
 const active=zones.data?.includes(selected)?selected:zones.data?.[0];
 return <><div className="page-head"><h1>ประวัติการตรวจใบ</h1></div>{zones.data?<><div className="zone-buttons" role="group" aria-label="เลือกโซน">{zones.data.map(zone=><button type="button" key={zone} className={`btn ${active===zone?'btn-primary':''}`} aria-pressed={active===zone} onClick={()=>setSelected(zone)}>โซน {zone}</button>)}</div>{active?<ZoneHistory key={active} zone={active}/>:<p>ยังไม่มีโซน</p>}</>:<Status {...zones}/>}</>;
}

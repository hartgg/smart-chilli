'use client';
import ZoneControl,{useZones} from '../zones';
import {Rows,useData,Status} from '../shared';
function ZoneHistory({zone}){
 const state=useData(`/api/diagnoses?zone=${encodeURIComponent(zone)}`);
 return <section className="panel"><div className="panel-head"><h2>โซน {zone}</h2><span className="muted">ล่าสุดไม่เกิน 100 รายการ</span></div>{state.data?<Rows rows={state.data.filter(row=>String(row.zone)===zone)}/>:<Status {...state}/>}</section>;
}
export default function History(){
 const {zone,zones,setZone}=useZones();
 return <><div className="page-head"><h1>ประวัติการตรวจใบ</h1></div><ZoneControl/><div className="zone-buttons" role="group" aria-label="เลือกโซนประวัติ">{zones.map(z=><button key={z} className={`btn ${z===zone?'btn-primary':''}`} aria-pressed={z===zone} onClick={()=>setZone(z)}>โซน {z}</button>)}</div><ZoneHistory key={zone} zone={zone}/></>;
}

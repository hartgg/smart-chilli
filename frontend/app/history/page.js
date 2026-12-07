'use client';
import ZoneControl,{useZones} from '../zones';
import {Rows,useData,Status} from '../shared';
function ZoneHistory({zone}){
 const state=useData(`/api/diagnoses?zone=${encodeURIComponent(zone)}`);
 return <section className="panel"><div className="panel-head"><h2>โซน {zone}</h2><span className="muted">ล่าสุดไม่เกิน 100 รายการ</span></div>{state.data?<Rows rows={state.data.filter(row=>String(row.zone)===zone)}/>:<Status {...state}/>}</section>;
}
export default function History(){
 const {zone}=useZones();
 return <><div className="page-head"><h1>ประวัติการตรวจใบ</h1></div><ZoneControl/><ZoneHistory key={zone} zone={zone}/></>;
}

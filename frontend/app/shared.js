'use client';
import Link from 'next/link';
import {useEffect,useState} from 'react';
export const labels={healthy:'ใบปกติ',anthracnose:'กลุ่มอาการแอนแทรคโนส',cercospora_leaf_spot:'กลุ่มใบจุด Cercospora',leaf_curl:'กลุ่มใบหงิก / ใบม้วน'};
export const date=value=>value?new Date(value).toLocaleString('th-TH',{timeZone:'Asia/Bangkok',hour12:false}):'ไม่ทราบเวลาถ่าย';
export function useData(url){const [data,setData]=useState(null),[error,setError]=useState(''),[retry,setRetry]=useState(0);useEffect(()=>{const c=new AbortController();setData(null);setError('');fetch(url,{signal:c.signal,cache:'no-store'}).then(async r=>{if(!r.ok)throw Error(r.status===404?'ไม่พบผลวิเคราะห์':'โหลดข้อมูลไม่สำเร็จ');return r.json();}).then(setData).catch(e=>{if(e.name!=='AbortError')setError(e.message);});return ()=>c.abort();},[url,retry]);return {data,error,reload:()=>setRetry(v=>v+1)};}
export function Status({error,reload}){return <div className="panel" role="status">{error||'กำลังโหลดข้อมูล…'}{error&&<button className="btn" onClick={reload}>ลองใหม่</button>}</div>;}
export function Rows({rows}){return rows.length?<ul className="rows">{rows.map(d=><li key={d.id}><Link href={`/result/${d.id}`}><img src={d.image_url} alt="ภาพใบพริก" width="56" height="56"/><span className="row-main"><b>{labels[d.disease]||d.disease}</b><small>{date(d.captured_at)} · โซน {d.zone} · คะแนน {(d.confidence*100).toFixed(1)}%</small></span><span className="tag tag-ok">ดูผล</span></Link></li>)}</ul>:<p className="muted">ยังไม่มีผลตรวจ เริ่มจากถ่ายหรือเลือกภาพใบพริก</p>;}

'use client';
import {Rows,useData,Status} from '../shared';
export default function History(){const state=useData('/api/diagnoses');return <><div className="page-head"><h1>ประวัติการตรวจใบ</h1></div><section className="panel"><p className="muted">ผลตรวจล่าสุดไม่เกิน 100 รายการ</p>{state.data?<Rows rows={state.data}/>:<Status {...state}/>}</section></>;}

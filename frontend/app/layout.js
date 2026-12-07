import './globals.css';
import {ZoneProvider} from './zones';
import Navigation from './navigation';
export const metadata = {title:'Smart Chilli',description:'ระบบต้นแบบติดตามแปลงและจำแนกภาพใบพริก'};
export const viewport = {width:'device-width',initialScale:1,viewportFit:'cover'};
export default function Layout({children}) { return <html lang="th"><body><ZoneProvider><Navigation/><main>{children}<footer className="site-footer"><span>Smart Chilli / ติดตามแปลงพริก</span><span>ระบบต้นแบบ · ผลจำแนกภาพยังไม่ยืนยันโดยผู้เชี่ยวชาญ</span></footer></main></ZoneProvider></body></html>; }

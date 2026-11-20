import './globals.css';
import Navigation from './navigation';
export const metadata = {title:'Smart Chilli',description:'ระบบต้นแบบติดตามแปลงและจำแนกภาพใบพริก'};
export const viewport = {width:'device-width',initialScale:1,viewportFit:'cover'};
export default function Layout({children}) { return <html lang="th"><body><Navigation/><main>{children}<footer className="site-footer"><span>SMART CHILLI / FIELD MONITOR</span><span>ระบบต้นแบบ · ผลจำแนกภาพยังไม่ยืนยันโดยผู้เชี่ยวชาญ</span></footer></main></body></html>; }

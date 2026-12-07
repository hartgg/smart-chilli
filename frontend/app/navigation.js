'use client';
import {useZones} from './zones';
import Link from 'next/link';
import {usePathname} from 'next/navigation';
export default function Navigation(){
 const path=usePathname();const {zone}=useZones();
 return <header className="top"><Link className="brand" href="/" aria-label="Smart Chilli หน้าหลัก"><svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M24 6C11 5 5 11 8 20c9 4 17-1 16-14Z" stroke="currentColor" strokeWidth="2"/><path d="m7 26 12-13M12 20l-1-6" stroke="currentColor" strokeWidth="2"/></svg><span>smart<span className="brand-light">chilli</span></span></Link><nav aria-label="เมนูหลัก">{[['/','ภาพรวมแปลง'],['/diagnose','ตรวจใบพริก'],['/history','ประวัติ']].map(([url,name])=><Link key={url} href={url} aria-current={path===url||(url==='/diagnose'&&path.startsWith('/result/'))?'page':undefined}>{name}</Link>)}</nav><span className="header-zone"><i/>แปลงทดลอง / โซน {zone}</span></header>;
}

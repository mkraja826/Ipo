import "./globals.css";
import type { ReactNode } from "react";
export const metadata = {title:"IPO Intelligence",description:"Indian Mainboard and SME IPO screener"};
export default function Layout({children}:{children:ReactNode}) {return <html lang="en"><body>{children}</body></html>}

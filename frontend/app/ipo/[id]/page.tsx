import Link from "next/link";
import {notFound} from "next/navigation";
export const dynamic="force-dynamic";
export default async function Detail({params}:{params:Promise<{id:string}>}){
 const {id}=await params;
 let row;
 try {
 const res=await fetch(new URL("/api/ipos/"+encodeURIComponent(id),process.env.IPO_API_URL||"http://127.0.0.1:8000"),{cache:"no-store",signal:AbortSignal.timeout(5000)});
 if(res.status===404)row=null;
 else if(res.ok)row=await res.json();
 }catch{}
 if(row===null)notFound();
 if(!row)return <main><Link href="/">Back to screener</Link><p role="status">IPO data unavailable.</p></main>;
 return <main><Link href="/">Back to screener</Link><header><p className="eyebrow">{row.board}</p><h1>{row.name||row.ipo_id}</h1><p>{row.symbol} · {row.status||"Unknown status"}</p></header>
 <section className="summary"><article><small>Estimated Listing Gain (model)</small><h2>—</h2><p>Insufficient verified data</p></article><article><small>IPO Health Score</small><h2>— / 100</h2><p>Scoring policy pending</p></article></section>
 <h2>Issue terms</h2><section className="records">{[["Opens",row.open_date],["Closes",row.close_date],["Allotment",row.allotment_date],["Price band",row.price_band_min_inr!=null&&row.price_band_max_inr!=null?`₹${row.price_band_min_inr} – ₹${row.price_band_max_inr}`:null],["Lot size (shares)",row.lot_size_shares]].map(([label,value])=><article key={label}><strong>{label}</strong><p>{value??"Unavailable"}</p></article>)}</section><p>Reported issue terms; verify against the official prospectus.</p>
 <h2>IPO intelligence</h2><section className="records">{["Subscription demand","Financial quality","Relative valuation","Market conditions","Issue structure and risk"].map(name=><article key={name}><strong>{name}</strong><p>Verified inputs not yet available.</p></article>)}</section>
 <h2>Listing information</h2><article><p>Listing date: {row.listing_date||"Unavailable"}</p><p>Source: {row.attribution||"Unavailable"}</p><p>Candidate record; not independently verified.</p></article>
 </main>
}

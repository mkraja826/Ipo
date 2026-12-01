export const dynamic = "force-dynamic";
type IPO = {ipo_id:string;name:string|null;board:string;status:string|null;listing_date:string|null;attribution:string|null};
type Data = {items:IPO[];total:number;data_status:string;fetched_at?:string;stale?:boolean};
export default async function Page({searchParams}:{searchParams:Promise<{board?:string;page?:string}>}) {
 const params=await searchParams;
 const board=["mainboard","sme"].includes(params.board||"")?params.board!:"";
 const page=Math.min(10000,Math.max(1,Math.floor(Number(params.page)||1)));
 let data:Data={items:[],total:0,data_status:"unavailable"};
 try {
 const url=new URL("/api/ipos",process.env.IPO_API_URL||"http://127.0.0.1:8000");
 url.searchParams.set("offset",String((page-1)*50));url.searchParams.set("limit","50");
 if(board)url.searchParams.set("board",board);
 const res=await fetch(url,{cache:"no-store",signal:AbortSignal.timeout(5000)});
 if(res.ok)data=await res.json();
 } catch {}
 const link=(p:number)=>"?board="+board+"&page="+p;
 return <main><header><p className="eyebrow">INDIAN EQUITY MARKETS</p><h1>IPO Intelligence</h1><p>Mainboard and SME screener</p></header>
 <nav aria-label="Board filter">{[["","All"],["mainboard","Mainboard"],["sme","SME"]].map(([v,label])=><a key={v} aria-current={board===v?"page":undefined} href={"?board="+v}>{label}</a>)}</nav>
 <section className="summary"><article><small>Matching candidates</small><h2>{data.data_status==="unavailable"?"—":data.total}</h2></article><article><small>Model status</small><h2>Not calibrated</h2></article></section>
 <p role="status">{data.data_status==="unavailable"?"Dataset unavailable. Try again later.": "Candidate data only. Predictions and health scores are withheld."}{data.stale?" Data is stale.":""}</p>
 {data.fetched_at&&<small>Fetched: {data.fetched_at}</small>}
 <section className="records">{data.items.map(r=><article key={r.ipo_id}><div className="row"><strong><a href={'/ipo/'+encodeURIComponent(r.ipo_id)}>{r.name||r.ipo_id}</a></strong><span>{r.board}</span></div><p>{r.status||"Unknown status"} · {r.listing_date||"Listing date unavailable"}</p><div className="summary"><div><small>Estimated Listing Gain (model)</small><h2>—</h2></div><div><small>IPO Health Score</small><h2>— / 100</h2></div></div><small>{r.attribution}</small></article>)}</section>
 <nav aria-label="Pagination">{page>1&&<a href={link(page-1)}>Previous</a>}{page*50<data.total&&<a href={link(page+1)}>Next</a>}</nav>
 </main>
}

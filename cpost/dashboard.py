"""Self-contained interactive HTML dashboard (plotly.js inlined, works offline)."""
import json
from pathlib import Path

import numpy as np
import plotly

from . import config as C
from .delivery import province_summary

PLOTLY_JS = Path(plotly.__file__).parent / "package_data" / "plotly.min.js"


def _records(df, cols, n=None):
    d = df[cols].head(n) if n else df[cols]
    return json.loads(d.replace({np.nan: None}).to_json(orient="records"))


def build(profile, plan, summary, routes, metrics, call, oda=None):
    top = plan.sort_values("priority_rank")
    winback = plan.sort_values("est_parcel_drop_2025", ascending=False)
    data = {
        "summary": summary,
        "provinces": _records(province_summary(plan), ["province", "fsas", "delivery_points", "door_points",
                                                       "convertible_points", "annual_savings", "capex",
                                                       "cmb_sites_needed", "est_parcel_drop_2025"]),
        "top_fsas": _records(top, ["priority_rank", "fsa", "province", "door_points", "convertible_points",
                                   "accommodated_points", "annual_savings", "capex", "cmb_sites_needed",
                                   "share_65_plus", "equity_flag", "wave"]
                           + [c for c in ("dwellings_per_km2", "cp_lc_routes", "cp_depot_name") if c in top.columns], 40),
        "q2": C.Q2_2026,
        "winback": _records(winback, ["fsa", "province", "rural", "pop_2021", "parcel_demand_share",
                                      "est_parcel_drop_2025"], 25),
        "routes": routes,
        "oda": oda,
        "churn": metrics,
        "call": _records(call, list(call.columns), 40),
        "cost": {"labour": C.LOADED_LABOUR_COST_PER_HOUR, "km": C.VEHICLE_COST_PER_KM,
                 "cap": C.CMB_SITE_CAPACITY, "walk": C.CMB_MAX_WALK_M, "published": C.PUBLISHED_ANNUAL_SAVINGS,
                 "capex": C.CMB_CAPEX_PER_POINT, "target": C.NATIONAL_DOOR_POINTS_TARGET,
                 "accom_households": C.ACCOMMODATION_PROGRAM_HOUSEHOLDS, "accom_uplift": C.ACCOMMODATION_UPLIFT,
                 "propensity": C.DOOR_PROPENSITY},
    }
    # Plotly's bundle has a literal U+FFFD in a regex; the escape is equivalent and safe to publish.
    plotly = PLOTLY_JS.read_text(encoding="utf-8").replace("�", "\\uFFFD")
    html = (TEMPLATE.replace("/*__PLOTLY__*/", plotly)
            .replace("/*__DATA__*/null", json.dumps(data, default=float)))
    out = C.OUT_DIR / "dashboard.html"
    out.write_text(html, encoding="utf-8")
    return out


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Canada Post Turnaround Analytics</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=Source+Sans+3:wght@400;500;600;700&display=swap">
<style>
/* Vintage airmail: a midnight-indigo band with a faint postmark pattern and an airmail-stripe edge, cream paper,
   stamp-style dashed frames on the figures, Playfair Display for titles and figures, Source Sans 3 for text.
   Indigo carries the data; coral and gold are the accents. */
:root{color-scheme:light;--band:#1E2350;--amber:#D4603F;--gold:#B98B36;--band-muted:#C3C6E0;--page:#F7F2E7;--surface:#FFFCF5;--ink:#1D2140;--ink2:#3E4266;
--muted:#6A6C85;--grid:#EDE6D6;--axis:#D6CCB6;--border:#E0D6C1;--s1:#3B4A9C;--s2:#D4603F;--s3:#B98B36;--good:#2F7D55;--crit:#B4412C;--warn-bg:#FBEADF;
--serif:"Playfair Display","Iowan Old Style",Georgia,serif;--sans:"Source Sans 3","Segoe UI",system-ui,sans-serif}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--page:#12142B;--surface:#1A1D3A;--ink:#F1ECE1;
--ink2:#CFCDE0;--muted:#A3A5C2;--grid:#262A4D;--axis:#353A63;--border:#2E3360;--s1:#8F9CF0;--s2:#EE8A6C;--s3:#D9B45F;--good:#5FBF8A;--crit:#E8806B;--warn-bg:#36231F}}
:root[data-theme="dark"]{color-scheme:dark;--page:#12142B;--surface:#1A1D3A;--ink:#F1ECE1;--ink2:#CFCDE0;--muted:#A3A5C2;--grid:#262A4D;
--axis:#353A63;--border:#2E3360;--s1:#8F9CF0;--s2:#EE8A6C;--s3:#D9B45F;--good:#5FBF8A;--crit:#E8806B;--warn-bg:#36231F}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:400 15.5px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
header{background-color:var(--band);color:#fff;padding:48px max(24px,calc((100% - 1232px)/2)) 40px;position:relative;
  background-image:repeating-radial-gradient(circle at 92% 30%,transparent 0 18px,rgba(195,198,224,.08) 18px 19px),
    repeating-linear-gradient(0deg,transparent 0 22px,rgba(195,198,224,.05) 22px 23px);
  border-bottom:10px solid transparent;
  border-image:repeating-linear-gradient(-45deg,#D4603F 0 14px,#F7F2E7 14px 22px,#3B4A9C 22px 36px,#F7F2E7 36px 44px) 10}
header .kicker{margin:0 0 12px;font:600 12.5px/1.3 var(--sans);letter-spacing:.2em;text-transform:uppercase;color:#E9A58E}
h1{font:600 clamp(38px,5.4vw,62px)/1.05 var(--serif);margin:0 0 14px;letter-spacing:-.005em;color:#FFFCF5;text-wrap:balance}
header p{margin:0;color:var(--band-muted);max-width:880px;font-size:16.5px}
nav{max-width:1280px;margin:0 auto;padding:0 24px;display:flex;gap:4px;flex-wrap:wrap;border-bottom:1px solid var(--border);background:var(--page)}
nav button{background:none;border:0;border-bottom:3px solid transparent;color:var(--muted);padding:16px 12px 13px;font:600 14.5px/1 var(--sans);cursor:pointer}
nav button:hover{color:var(--ink)}
nav button[aria-selected=true]{color:var(--ink);border-color:var(--amber)}
main{max-width:1280px;margin:auto;padding:24px 24px 56px;overflow-x:hidden}@media(max-width:600px){main,nav{padding-left:16px;padding-right:16px}header{padding:32px 16px 28px}}section{display:none}section.on{display:block}
h2{font:600 clamp(28px,3.4vw,38px)/1.12 var(--serif);margin:30px 0 10px}
h2::after{content:"";display:block;width:64px;height:4px;margin-top:10px;background:linear-gradient(90deg,var(--amber) 0 50%,var(--s1) 50% 100%)}h3{font:600 15px/1.35 var(--sans);margin:0 0 6px}.sub{color:var(--muted);margin:0 0 14px;max-width:80ch}
header p.byline{margin-top:12px;font:500 13px/1.4 var(--sans);color:var(--band-muted)}header p.byline b{color:#fff;font-weight:600}
footer{background:var(--band);color:var(--band-muted);font-size:13px;padding:24px max(24px,calc((100% - 1232px)/2)) 34px;
  border-top:6px solid transparent;border-image:repeating-linear-gradient(-45deg,#D4603F 0 14px,#F7F2E7 14px 22px,#3B4A9C 22px 36px,#F7F2E7 36px 44px) 6}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:16px}
.tile{background:var(--surface);border:1px solid var(--border);outline:1.5px dashed var(--axis);outline-offset:-7px;padding:18px 20px;box-shadow:0 2px 0 var(--border)}
.tile .k{color:var(--muted);font-size:11.5px;font-weight:600;letter-spacing:.12em;text-transform:uppercase}.tile .v{font:600 34px/1.08 var(--serif);margin-top:8px;font-variant-numeric:lining-nums tabular-nums;color:var(--s1)}.tile .n{color:var(--muted);font-size:12.5px;margin-top:4px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:900px){.grid2{grid-template-columns:1fr}}
.card{background:var(--surface);border:1px solid var(--border);box-shadow:0 1px 0 var(--border);padding:20px 22px;margin-top:18px;min-width:0}
.chart{width:100%;max-width:100%;height:340px}.map{height:440px}
.tbl{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13.5px}th,td{padding:8px 8px;border-bottom:1px solid var(--grid);text-align:right;white-space:nowrap}
th{color:var(--muted);font-weight:600;font-size:12.5px;position:sticky;top:0;background:var(--surface);border-bottom-color:var(--border)}td:first-child,th:first-child{text-align:left}
td.l,th.l{text-align:left;white-space:normal;min-width:220px}.num{font-variant-numeric:tabular-nums}
.banner{background:var(--warn-bg);border:1px solid var(--border);border-left:6px solid var(--amber);padding:12px 16px;margin:14px 0}
.seg{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.seg button{border:1px solid var(--border);background:var(--surface);color:var(--ink);
border-radius:999px;padding:8px 15px;font:600 13.5px/1 var(--sans);cursor:pointer}.seg button:hover{border-color:var(--s1)}.seg button[aria-pressed=true]{background:var(--band);color:#fff;border-color:var(--band)}
a{color:var(--s1)}.flag{color:var(--crit);font-weight:600}ul{padding-left:20px}li{margin:4px 0}code{font-size:12.5px}
</style></head><body>
<header><p class="kicker">Delivery network · Route optimization · Parcel win-back</p><h1>Canada Post Turnaround Analytics</h1>
<p>Cut delivery cost and win back parcel customers. The delivery network model combines Canada Post's own delivery-point, delivery-mode and address-range data (July 2017) with the 2021 Census and Statistics Canada's National Address Register (10.7M buildings, 16.2M addresses, June 2026) across all 1,646 postal Forward Sortation Areas (FSAs). The customer churn model uses simulated customers until real CRM and billing data are connected. Independent analysis, not produced by or affiliated with Canada Post.</p>
<p class="byline">Analysis and design by <b>Osman Zakaria, PMP</b></p></header>
<nav id="tabs"></nav><main>
<section id="delivery">
 <h2>Where Canada Post stands (Q2 2026)</h2>
 <p class="sub">From Canada Post's 2026 Second Quarter Financial Report (period ended July 4, 2026).</p>
 <div class="tiles" id="qTiles"></div>
 <h2>Door-to-door to community mailbox conversion</h2>
 <p class="sub">Delivery points by mode come from Canada Post's Householder data for each FSA. Which door-eligible homes are still door-to-door is estimated from census construction periods, calibrated to about 4 million door-to-door addresses nationally.</p>
 <div class="tiles" id="dTiles"></div>
 <div class="grid2"><div class="card"><h3>Annual savings by province</h3><div id="cProv" class="chart"></div></div>
 <div class="card"><h3>Rollout waves</h3><p class="sub">Each wave converts about a third of the points. Highest-priority FSAs go first; priority is savings weighted by readiness (fewer accommodation requests, no equity flag).</p><div id="cWave" class="chart" style="height:280px"></div></div></div>
 <div class="card"><h3>Top 40 FSAs to convert first</h3><div class="tbl" id="tTop"></div></div>
</section>
<section id="routes">
 <h2>Community mailbox siting and route optimization</h2>
 <p class="sub"><b>Real-address</b> cases are the results. Each runs the whole FSA on National Address Register buildings with Canada Post delivery modes, in carrier zones from the real depot, with distances along real streets. <b>Method checks</b> rerun the same FSAs on a synthetic 1,500-home street grid with the same mix of homes. That simpler method is the fallback for the 40 FSAs without enough address data, and it is shown here only to confirm it agrees with the real-address results. CMBs are sited by capacitated facility location with min-cost-flow assignment; routes come from Clarke-Wright savings plus 2-opt and relocation.</p>
 <div class="seg" id="fsaPick"></div><div class="tiles" id="rTiles"></div>
 <div class="grid2"><div class="card"><h3>Before: door-to-door walking routes</h3><div id="mBefore" class="chart map"></div></div>
 <div class="card"><h3>After: community mailboxes on a vehicle route</h3><div id="mAfter" class="chart map"></div></div></div>
 <div class="card"><h3>Daily delivery hours per 1,000 homes, before vs after</h3><p class="sub">Real bars are the results. Method-check bars rerun the same FSAs on a synthetic street grid with the same mix of homes, to confirm the simpler method used where address data is missing gives the same picture.</p><div id="cHours" class="chart" style="height:280px"></div></div>
</section>
<section id="churn">
 <h2>Business customer churn early warning</h2>
 <div class="banner"><b>Simulated customers.</b> No Canada Post customer data is public. The 8,000 business shippers here are simulated, including the 2024 and 2025 strikes and the January 2026 price increase. The model, features and call list run unchanged on real CRM and billing extracts (schema in README.md).</div>
 <div class="tiles" id="kTiles"></div>
 <div class="grid2"><div class="card"><h3>Total parcels per month (simulated customers)</h3><div id="cVol" class="chart"></div></div>
 <div class="card"><h3>On-time delivery rate</h3><div id="cOT" class="chart"></div></div>
 <div class="card"><h3>Churners caught vs share of customers contacted</h3><div id="cGain" class="chart"></div></div>
 <div class="card"><h3>Calibration: predicted vs observed churn</h3><div id="cCal" class="chart"></div></div>
 <div class="card"><h3>What drives churn (permutation importance)</h3><div id="cImp" class="chart"></div></div>
 <div class="card"><h3>Recommended retention actions</h3><div id="cAct" class="chart"></div></div></div>
 <div class="card"><h3>Sales call list, ranked by expected value of the retention action</h3><div class="tbl" id="tCall"></div></div>
</section>
<section id="winback">
 <h2>Where the parcel volume went</h2>
 <p class="sub">Canada Post's parcel volume fell by 79 million pieces (32.6%) in 2025 compared with 2024, as business customers moved shipments to other carriers during the labour disruption. The parcels were delivered by competitors, not lost in transit. This view allocates the drop to FSAs by modelled parcel demand (households, income, working from home and education) to set win-back sales targets by territory.</p>
 <div class="grid2"><div class="card"><h3>Top 25 FSAs by estimated 2025 parcel volume drop</h3><div id="cWin" class="chart" style="height:560px"></div></div>
 <div class="card"><h3>By province</h3><div class="tbl" id="tProvWin"></div></div></div>
</section>
<section id="method">
 <h2>Method and assumptions</h2>
 <div class="card" id="methodBody"></div>
</section>
</main>
<footer>© 2026 Osman Zakaria, PMP. Independent analysis; not produced by or affiliated with Canada Post.</footer>
<script>/*__PLOTLY__*/</script>
<script>
const D=/*__DATA__*/null;
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const fmt=(v,d=0)=>v==null||isNaN(v)?'—':Number(v).toLocaleString('en-CA',{maximumFractionDigits:d,minimumFractionDigits:d});
const money=(v)=>v==null?'—':Math.abs(v)>=1e9?'$'+fmt(v/1e9,2)+'B':Math.abs(v)>=1e6?'$'+fmt(v/1e6,1)+'M':Math.abs(v)>=1e3?'$'+fmt(v/1e3,0)+'K':'$'+fmt(v,0);
const big=v=>v>=1e6?fmt(v/1e6,2)+'M':v>=1e3?fmt(v/1e3,1)+'K':fmt(v);
const pct=(v,d=1)=>v==null?'—':fmt(v*100,d)+'%';
const tiles=(id,arr)=>document.getElementById(id).innerHTML=arr.map(([k,v,n])=>`<div class="tile"><div class="k">${k}</div><div class="v">${v}</div>${n?`<div class="n">${n}</div>`:''}</div>`).join('');
function table(id,rows,cols){document.getElementById(id).innerHTML='<table><thead><tr>'+cols.map(c=>`<th class="${c.l?'l':''}">${c.h}</th>`).join('')+
 '</tr></thead><tbody>'+rows.map(r=>'<tr>'+cols.map(c=>`<td class="${c.l?'l':'num'}">${c.f?c.f(r[c.k],r):r[c.k]}</td>`).join('')+'</tr>').join('')+'</tbody></table>'}
function base(extra={}){const ink=css('--ink2'),grid=css('--grid');return Object.assign({paper_bgcolor:'rgba(0,0,0,0)',plot_bgcolor:'rgba(0,0,0,0)',
 font:{family:'Source Sans 3,Segoe UI,system-ui,sans-serif',color:ink,size:12.5},margin:{l:56,r:16,t:8,b:40},showlegend:false,
 xaxis:{gridcolor:grid,zerolinecolor:css('--axis'),linecolor:css('--axis')},yaxis:{gridcolor:grid,zerolinecolor:css('--axis'),linecolor:css('--axis')},
 hoverlabel:{bgcolor:css('--surface'),bordercolor:css('--axis'),font:{color:css('--ink')}}},extra)}
const cfg={displayModeBar:false,responsive:true};
const REAL=r=>r.source.includes('real');
const SG=(()=>{try{const c=document.createElement('canvas');return c.getContext('webgl2')||c.getContext('webgl')?'scattergl':'scatter'}catch(e){return 'scatter'}})();
const plot=(id,tr,lay)=>Plotly.react(id,tr,base(lay),cfg);

const TABS=[['delivery','Delivery network'],['routes','Route optimizer'],['churn','Customer churn'],['winback','Parcel win-back'],['method','Method & assumptions']];
let cur=localGet('tab')||'delivery';
function localGet(k){try{return localStorage.getItem('cp_'+k)}catch(e){return null}}
function localSet(k,v){try{localStorage.setItem('cp_'+k,v)}catch(e){}}
function showTab(t){cur=t;localSet('tab',t);document.querySelectorAll('section').forEach(s=>s.classList.toggle('on',s.id===t));
 document.querySelectorAll('nav button').forEach(b=>b.setAttribute('aria-selected',b.dataset.t===t));renderAll();document.querySelectorAll('#'+t+' .chart').forEach(d=>d.data&&Plotly.Plots.resize(d))}
document.getElementById('tabs').innerHTML=TABS.map(([t,l])=>`<button data-t="${t}">${l}</button>`).join('');
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>showTab(b.dataset.t));

function renderDelivery(){const s=D.summary,q=D.q2,src=s.points_source||{};
 tiles('qTiles',[['Loss before tax, Q2 2026',money(q.segment_loss_before_tax_q2),'Canada Post segment; '+money(q.segment_loss_before_tax_h1)+' in the first half'],
 ['Government funding received',money(q.funding_received_total),money(q.funding_approved_remaining)+' more approved to March 2027'],
 ['Parcel revenue, Q2',money(q.parcel_revenue_q2),'+'+pct(q.parcel_revenue_growth_q2,1)+' revenue, +'+pct(q.parcel_volume_growth_q2,1)+' volume vs Q2 2025'],
 ['Transaction mail revenue, Q2',pct(q.transaction_mail_revenue_growth_q2,1),'vs Q2 2025'],
 ['Conversions announced',big(q.conversion_wave_late_2026.addresses+q.conversion_wave_2027.addresses),
  `${big(q.conversion_wave_late_2026.addresses)} in ${q.conversion_wave_late_2026.communities} communities (late 2026–early 2027), ${big(q.conversion_wave_2027.addresses)} in ${q.conversion_wave_2027.communities} (2027)`],
 ['Delivery Accommodation Program',fmt(q.accommodation_households),'households today']]);
 tiles('dTiles',[['Residential delivery points',big(s.delivery_points),`${fmt(src['Canada Post 2017']||0)} FSAs from Canada Post counts, ${fmt(src.census||0)} from census`],
 ['Door-to-door today',big(s.door_points),'calibrated national total'],
 ['Convertible to CMB',big(s.convertible_points),big(s.accommodated_points)+' keep door delivery (accommodation)'],
 ['Business points',big(s.business_points),'keep business delivery'],['Letter carrier routes',s.cp_lc_routes?big(s.cp_lc_routes):'—','Canada Post Householder data'],
 ['Annual savings',money(s.annual_savings),'govt. estimate ~'+money(D.cost.published)],['One-time capital',money(s.capex),'CMB units and installation'],
 ['Payback',fmt(s.payback_years,1)+' yrs',''],['New CMB sites',big(s.cmb_sites_needed),D.cost.cap+' compartments per site'],
 ['FSAs needing extra engagement',fmt(s.equity_flag_fsas),'older and lower-income']]);
 const pv=[...D.provinces].sort((a,b)=>a.annual_savings-b.annual_savings);
 plot('cProv',[{type:'bar',orientation:'h',y:pv.map(r=>r.province),x:pv.map(r=>r.annual_savings),marker:{color:css('--s1')},
  customdata:pv.map(r=>[r.convertible_points,r.cmb_sites_needed]),hovertemplate:'%{y}: $%{x:,.0f}/yr<br>%{customdata[0]:,.0f} points, %{customdata[1]:,.0f} sites<extra></extra>'}],
  {xaxis:{tickprefix:'$',gridcolor:css('--grid')},yaxis:{automargin:true},bargap:.25,margin:{l:60,r:16,t:8,b:40}});
 const w=Object.entries(s.waves);
 plot('cWave',[{type:'bar',x:w.map(([k])=>'Wave '+k),y:w.map(([,v])=>v.annual_savings),marker:{color:css('--s1')},
  text:w.map(([,v])=>fmt(v.fsas)+' FSAs'),textposition:'outside',customdata:w.map(([,v])=>v.points),
  hovertemplate:'%{x}: $%{y:,.0f}/yr<br>%{customdata:,.0f} points, %{text}<extra></extra>'}],{yaxis:{tickprefix:'$',gridcolor:css('--grid')},bargap:.5});
 table('tTop',D.top_fsas,[{h:'Rank',k:'priority_rank',f:v=>fmt(v)},{h:'FSA',k:'fsa'},{h:'Prov.',k:'province'},{h:'Door points',k:'door_points',f:v=>fmt(v)},
 {h:'Convertible',k:'convertible_points',f:v=>fmt(v)},{h:'Keep door',k:'accommodated_points',f:v=>fmt(v)},{h:'Annual savings',k:'annual_savings',f:money},
 {h:'Capital',k:'capex',f:money},{h:'CMB sites',k:'cmb_sites_needed',f:v=>fmt(v)},{h:'Homes / km²',k:'dwellings_per_km2',f:v=>fmt(v)},{h:'Age 65+',k:'share_65_plus',f:v=>pct(v)},
 {h:'Equity flag',k:'equity_flag',f:v=>v?'<span class="flag">⚑ Yes</span>':'No'},{h:'Wave',k:'wave',f:v=>fmt(v)},
 {h:'LC routes',k:'cp_lc_routes',f:v=>fmt(v)},{h:'Main depot',k:'cp_depot_name',l:1,f:v=>v||'—'}]);}

let pick=0;
function renderRoutes(){const R=D.routes;if(!R.length)return;
 document.getElementById('fsaPick').innerHTML=R.map((r,i)=>`<button aria-pressed="${i===pick}" data-i="${i}">${r.fsa} · ${r.province} · ${REAL(r)?'real addresses':'method check'}</button>`).join('');
 document.querySelectorAll('#fsaPick button').forEach(b=>b.onclick=()=>{pick=+b.dataset.i;renderRoutes()});
 const r=R[pick],b=r.before,a=r.after;
 tiles('rTiles',[['Households modelled',fmt(r.sample_households),`${r.mix.door} door, ${r.mix.existing_cmb} CMB, ${r.mix.lobby_units} apartment`],
 ['Data',REAL(r)?'Real addresses':'Method check',r.oda_coverage!=null?`${r.source.split(' ')[0]}: ${fmt(r.oda_locations)} buildings, ${pct(r.oda_coverage,0)} of homes, ${pct(r.postal_match_rate||0,0)} with a Canada Post delivery mode, ${r.zones} zones; distances: ${r.distance_model||'straight line × 1.3'}`:'Synthetic street grid, same mix of homes, scaled ×'+fmt(r.scale_factor,1)],
 ...(r.cp_routes?[['Canada Post today',`${r.cp_routes.lc} + ${r.cp_routes.ss} routes`,`letter carrier + suburban (2017); model: ${fmt(r.model_hours_per_cp_route,1)} delivery h per route`],
   ['Depot',r.depot_name||'—',r.depot_geocode||'']]:[]),
 ['CMB sites after',fmt(r.cmb_sites_after),'was '+r.cmb_sites_existing],['Average walk to CMB',fmt(r.mean_walk_to_cmb_m)+' m','max '+fmt(r.max_walk_to_cmb_m)+' m (limit '+D.cost.walk+' m)'],
 ['Routes',`${b.walk_routes+b.drive_routes} → ${a.drive_routes}`,`${b.walk_routes} walking loops + ${b.drive_routes} vehicle → vehicle only`],
 ['Daily delivery cost',`${money(b.daily_cost)} → ${money(a.daily_cost)}`,pct(1-a.daily_cost/b.daily_cost,0)+' lower'],
 ['FSA saving (route model)',money(r.annual_saving_fsa_bottom_up)+'/yr','labour and vehicle only'],['FSA saving (cost model)',money(r.annual_saving_fsa_top_down)+'/yr','all-in unit costs']]);
 const P=r.plot,mut=css('--muted');
 const pts=(k,name,sym,col,size)=>({type:SG,mode:'markers',name,x:P.points[k].map(p=>p[0]),y:P.points[k].map(p=>p[1]),
  marker:{symbol:sym,color:col,size},hovertemplate:name+'<extra></extra>'});
 const lines=(routes,col,name)=>routes.map(rt=>rt.slice(1,-1)).map((rt,i)=>({type:SG,mode:'lines',name:name+' '+(i+1),x:rt.map(p=>p[0]),y:rt.map(p=>p[1]),
  line:{color:col,width:2},opacity:.85,hovertemplate:name+' '+(i+1)+'<extra></extra>'}));
 const depot={type:'scatter',mode:'markers+text',x:[P.depot[0]],y:[P.depot[1]],text:['Depot'],textposition:'middle right',
  marker:{symbol:'diamond',size:12,color:css('--ink')},hovertemplate:'Depot<extra></extra>',textfont:{color:css('--ink2')},showlegend:false};
 const lay={xaxis:{visible:false,scaleanchor:'y'},yaxis:{visible:false},margin:{l:4,r:4,t:4,b:4},showlegend:true,
  legend:{orientation:'h',y:-.02,font:{size:11}}};
 const hide=t=>Object.assign(t,{showlegend:false});
 const wl=lines(P.routes_before_walk,css('--s1'),'Walking route');wl.forEach((t,i)=>i&&hide(t));wl[0]&&(wl[0].name='Walking route');
 plot('mBefore',[pts('cmb','Already on CMB','circle',mut,4),pts('lobby','Apartment lobby','square',css('--s3'),REAL(r)?5:9),...wl,pts('door','Door-to-door home','circle',css('--s1'),5),depot],lay);
 const al=lines(P.routes_after,css('--s2'),'Vehicle route');al.forEach((t,i)=>i&&hide(t));al[0]&&(al[0].name='Vehicle route');
 const homes=['door','cmb'].flatMap(k=>P.points[k]);
 plot('mAfter',[{type:SG,mode:'markers',name:'Home (uses CMB)',x:homes.map(p=>p[0]),y:homes.map(p=>p[1]),marker:{color:mut,size:4},hovertemplate:'Home<extra></extra>'},
  pts('lobby','Apartment lobby','square',css('--s3'),REAL(r)?5:9),...al,
  {type:'scatter',mode:'markers',name:'CMB site',x:P.sites_after.map(s=>s[0]),y:P.sites_after.map(s=>s[1]),
   marker:{color:css('--s2'),size:P.sites_after.map(s=>REAL(r)?4+s[2]/16:8+s[2]/6),line:{color:css('--surface'),width:2}},
   customdata:P.sites_after.map(s=>s[2]),hovertemplate:'CMB site: %{customdata} households<extra></extra>'},depot],lay);
 const per=r=>1000/r.sample_households,lab=R.map(r=>r.fsa+(REAL(r)?' (real)':' (method check)'));
 plot('cHours',[{type:'bar',name:'Before',x:lab,y:R.map(r=>(r.before.walk_hours+r.before.drive_hours)*per(r)),marker:{color:css('--s1')},hovertemplate:'%{x} before: %{y:.2f} h/day per 1,000 homes<extra></extra>'},
  {type:'bar',name:'After',x:lab,y:R.map(r=>r.after.drive_hours*per(r)),marker:{color:css('--s2')},hovertemplate:'%{x} after: %{y:.2f} h/day per 1,000 homes<extra></extra>'}],
  {barmode:'group',bargap:.35,bargroupgap:.08,showlegend:true,legend:{orientation:'h',y:1.12},yaxis:{title:{text:'hours / day per 1,000 homes'},gridcolor:css('--grid')}});}

function renderChurn(){const M=D.churn,g=M.gbm,lb=M.logistic_baseline,L=M.live;
 tiles('kTiles',[['Out-of-time AUC',fmt(g.auc,3),'logistic baseline '+fmt(lb.auc,3)],['Top-10% lift',fmt(g.lift_top10,1)+'×','base churn rate '+pct(g.base_rate)],
 ['Churners caught in top 10%',pct(g.recall_top10,0),'revenue captured '+pct(g.revenue_captured_top10,0)],['Customers scored (Sep 2026)',fmt(L.customers_scored),''],
 ['Expected churners, next 3 months',fmt(L.expected_churners_next_3m),''],['Revenue at risk',money(L.revenue_at_risk),'probability × annual revenue'],
 ['Call list',fmt(L.call_list_size),'expected value '+money(L.call_list_expected_value)]]);
 const mt=M.monthly_totals,strikes=['2024-11','2024-12','2025-09','2025-10'];
 const shapes=strikes.map(m=>({type:'rect',xref:'x',yref:'paper',x0:m+'-01',x1:addMonth(m),y0:0,y1:1,fillcolor:css('--grid'),opacity:.6,line:{width:0},layer:'below'}));
 const ann=[{x:'2024-12-01',y:1,yref:'paper',text:'2024 strike',showarrow:false,yanchor:'bottom',font:{size:11,color:css('--ink2')}},
  {x:'2025-10-01',y:1,yref:'paper',text:'2025 strikes',showarrow:false,yanchor:'bottom',font:{size:11,color:css('--ink2')}},
  {x:'2026-01-15',y:1,yref:'paper',text:'Price increase',showarrow:false,yanchor:'bottom',font:{size:11,color:css('--ink2')}}];
 const xs=mt.map(r=>r.month+'-15');
 plot('cVol',[{type:'scatter',mode:'lines+markers',x:xs,y:mt.map(r=>r.parcels),line:{color:css('--s1'),width:2},marker:{size:8,line:{color:css('--surface'),width:2}},hovertemplate:'%{x|%b %Y}: %{y:,.0f} parcels<extra></extra>'}],
  {shapes,annotations:ann,margin:{l:64,r:16,t:24,b:40},xaxis:{type:'date',gridcolor:css('--grid')},yaxis:{rangemode:'tozero',gridcolor:css('--grid')},hovermode:'x unified'});
 plot('cOT',[{type:'scatter',mode:'lines+markers',x:xs,y:mt.map(r=>r.on_time),line:{color:css('--s1'),width:2},marker:{size:8,line:{color:css('--surface'),width:2}},hovertemplate:'%{x|%b %Y}: %{y:.1%}<extra></extra>'}],
  {shapes,annotations:ann,margin:{l:56,r:16,t:24,b:40},xaxis:{type:'date',gridcolor:css('--grid')},yaxis:{tickformat:'.0%',gridcolor:css('--grid')},hovermode:'x unified'});
 const G=M.gains;
 plot('cGain',[{type:'scatter',mode:'lines',name:'Model',x:G.map(r=>r.pct_contacted),y:G.map(r=>r.pct_churners_caught*100),line:{color:css('--s1'),width:2},hovertemplate:'Contact %{x}% → catch %{y:.0f}% of churners<extra></extra>'},
  {type:'scatter',mode:'lines',name:'Random',x:[0,100],y:[0,100],line:{color:css('--muted'),width:2,dash:'dash'},hoverinfo:'skip'}],
  {showlegend:true,legend:{orientation:'h',y:1.12},xaxis:{title:{text:'% of customers contacted'},ticksuffix:'%',gridcolor:css('--grid')},yaxis:{title:{text:'% of churners caught'},ticksuffix:'%',gridcolor:css('--grid')}});
 const cal=M.calibration,mx=Math.max(...cal.map(c=>Math.max(c.predicted,c.observed)))*1.05;
 plot('cCal',[{type:'scatter',mode:'lines',x:[0,mx],y:[0,mx],line:{color:css('--muted'),dash:'dash',width:2},hoverinfo:'skip'},
  {type:'scatter',mode:'markers',x:cal.map(c=>c.predicted),y:cal.map(c=>c.observed),marker:{color:css('--s1'),size:10,line:{color:css('--surface'),width:2}},hovertemplate:'Predicted %{x:.1%}, observed %{y:.1%}<extra></extra>'}],
  {xaxis:{title:{text:'Predicted churn (decile mean)'},tickformat:'.0%',gridcolor:css('--grid')},yaxis:{title:{text:'Observed churn'},tickformat:'.0%',gridcolor:css('--grid')}});
 const im=M.importance.slice(0,12).reverse();
 plot('cImp',[{type:'bar',orientation:'h',y:im.map(r=>r.feature.replaceAll('_',' ')),x:im.map(r=>r.auc_drop),marker:{color:css('--s1')},hovertemplate:'%{y}: AUC drops %{x:.3f} when shuffled<extra></extra>'}],
  {yaxis:{automargin:true},xaxis:{title:{text:'AUC drop when shuffled'},gridcolor:css('--grid')},margin:{l:150,r:16,t:8,b:44}});
 const ac=Object.entries(L.actions).sort((a,b)=>a[1]-b[1]);
 plot('cAct',[{type:'bar',orientation:'h',y:ac.map(a=>a[0].replaceAll('_',' ')),x:ac.map(a=>a[1]),marker:{color:css('--s1')},hovertemplate:'%{y}: %{x} customers<extra></extra>'}],
  {yaxis:{automargin:true},xaxis:{title:{text:'customers on call list'},gridcolor:css('--grid')},margin:{l:150,r:16,t:8,b:44}});
 table('tCall',D.call,[{h:'Customer',k:'customer_id'},{h:'Segment',k:'segment',f:v=>v.replaceAll('_',' ')},{h:'FSA',k:'fsa'},{h:'Annual revenue',k:'annual_revenue',f:money},
 {h:'Churn prob.',k:'churn_prob',f:v=>pct(v,0)},{h:'At risk',k:'revenue_at_risk',f:money},{h:'Why',k:'top_reasons',l:1},
 {h:'Action',k:'recommended_action',f:v=>v.replaceAll('_',' ')},{h:'Expected value',k:'expected_value_of_action',f:money}]);}
function addMonth(m){let [y,mo]=m.split('-').map(Number);mo++;if(mo>12){mo=1;y++}return `${y}-${String(mo).padStart(2,'0')}-01`}

function renderWin(){const w=[...D.winback].reverse();
 plot('cWin',[{type:'bar',orientation:'h',y:w.map(r=>r.fsa+' ('+r.province+')'),x:w.map(r=>r.est_parcel_drop_2025),marker:{color:css('--s1')},
  customdata:w.map(r=>r.pop_2021),hovertemplate:'%{y}: %{x:,.0f} fewer parcels (est.)<br>population %{customdata:,.0f}<extra></extra>'}],
  {yaxis:{automargin:true},xaxis:{gridcolor:css('--grid')},margin:{l:90,r:16,t:8,b:40},bargap:.25});
 const pv=[...D.provinces].sort((a,b)=>b.est_parcel_drop_2025-a.est_parcel_drop_2025);
 table('tProvWin',pv,[{h:'Province',k:'province'},{h:'FSAs',k:'fsas',f:v=>fmt(v)},{h:'Volume drop (est.)',k:'est_parcel_drop_2025',f:v=>big(v)},
  {h:'Share',k:'est_parcel_drop_2025',f:v=>pct(v/79e6)}]);}

function renderMethod(){const c=D.cost,s=D.summary,u=s.unit_costs;
 document.getElementById('methodBody').innerHTML=`
 <h3>Data</h3><ul><li>Statistics Canada, 2021 Census Profile for Forward Sortation Areas (98-401-X2021013): dwelling type, construction period, age, income, work location, industry. 1,646 FSAs, 36.99M people.</li>
 <li>Confidence-interval files (98-401-X2021013CI, 98-401-X2021003CI): the width of the 95% CI on full-time employment income flags FSAs with unreliable sample estimates (${fmt(D.summary.fsas)} FSAs modelled).</li>
 <li>Land area and 2016 population are blank for FSAs in this census release. Land area and density come from the StatCan 2021 FSA Boundary File, and rurality from the Canada Post convention (0 in the second character).</li>
 <li>Canada Post data products, release effective July 17, 2017: Householder Data (points of call by FSA, route and delivery mode; ${s.cp_lc_routes?big(s.cp_lc_routes):'—'} letter carrier routes), Delivery Mode Data (mode and route of 902K postal codes), and Postal Code Address Data (1.8M civic number ranges). Door-to-door conversions were paused from 2015 to 2025, so 2017 delivery modes are close to the 2026 starting point.${D.oda&&D.oda.postal_match_rate!=null?` ${pct(D.oda.postal_match_rate,0)} of addresses matched a Canada Post postal code and route.`:''}${D.oda&&D.oda.depots?` ${fmt(D.oda.depots.address_matched)} of ${fmt(D.oda.depots.installations)} delivery installations geocoded from their street address.`:''}</li>
 <li>Canada Post 2026 Second Quarter Financial Report: financial position, conversion schedule and accommodation program size.</li>
 <li>Canada Post 2025 annual results (April 20, 2026): parcel volume down 79 million pieces (32.6%) and parcel revenue down $850 million (30.1%) from 2024. The volume drop is allocated to FSAs in proportion to modelled parcel demand. It is a territory target, not observed customer losses by area.</li></ul>
 <h3>Delivery cost model</h3><ul><li>Annual cost per point: door ${money(u.door)} and CMB ${money(u.cmb)} (Canada Post 2025 Annual Report); lobby ${money(u.lobby)} and rural ${money(u.rural)} are assumptions.</li>
 <li>Door-eligible points: Canada Post letter-carrier houses plus duplex flats (census share of letter-carrier apartments). Suburban-service, lock-box and rural points are already centralized. Which door-eligible points are still door-to-door follows census construction period (relative propensity pre-1981 1, 1981-90 ${c.propensity['1981_1990']}, post-1990 ${c.propensity.post1990}), scaled to ${big(c.target)} nationally (pre-1981 share ${pct(s.pre1981_door_share,0)}).</li>
 <li>Accommodation: today's program (${fmt(c.accom_households)} households) as a share of households already on centralized delivery (${pct(s.accommodation_base_rate,2)}), scaled by each FSA's share of maintainers aged 75+ (uplift ×${c.accom_uplift}). CMB capital ${money(c.capex)} per compartment.</li>
 <li>Sanity check: the federal government estimates close to ${money(c.published)} a year once about 4M addresses are converted; this model gives ${money(s.annual_savings)}. The door-vs-CMB cost gap is the dominant assumption.</li></ul>
 <h3>Route optimizer</h3><ul><li>Street-grid network distance (driveway + street + detour to the nearest cross street). Walking 4.5 km/h, vehicle 25 km/h, carriers driven to and from their walk.</li>
 <li>CMB siting: greedy maximum coverage → min-cost-flow capacitated assignment (≤${c.cap} households per site, ≤${c.walk} m walk) → close surplus sites → re-centre on members.</li>
 <li>Routing: Clarke-Wright savings under a shift-time limit → 2-opt → inter-route relocation → 2-opt. Labour $${c.labour}/h, vehicle $${c.km}/km, 250 days a year.</li>
 <li>Real-address cases use ${D.oda&&D.oda.source==='NAR'?`Statistics Canada's National Address Register (released June 26, 2026; ${fmt(D.oda.locations)} buildings, ${fmt(D.oda.addresses)} addresses, all 13 provinces and territories). Each NAR building is one delivery location, its addresses are its units, and the building-use code separates homes from non-residential buildings. The mailing postal code links each address directly to Canada Post's delivery mode and route; postal codes created after 2017 count as new developments already on community mailboxes`:`Statistics Canada's Open Database of Addresses (${D.oda?fmt(D.oda.locations):'—'} delivery locations). Addresses at the same coordinates count as one location`}. Matched addresses take their Canada Post delivery mode: block face = home, apartment building = lobby, suburban service = already centralized; business, PO box and rural points are left out. Unmatched locations with 5+ units are lobbies. Canada Post counts set how many homes there are and the address file sets where they are. Door-to-door delivery is assigned by whole letter-carrier route up to the modelled share, and routes start from the FSA's main Canada Post depot. Distances inside each carrier zone are shortest paths on the StatCan 2021 Road Network File (densified every 25 m, plus the walk from the sidewalk to each building); depot legs and points over 300 m from a road use straight line × 1.3.${D.oda&&D.oda.has_boundary_file?` Every address is assigned to its FSA by point-in-polygon against the StatCan 2021 FSA Boundary File; ${fmt(D.oda.fsas_usable)} FSAs have enough address coverage (≥60% of census homes) for real-address routing.`:' FSAs come from ODA postal codes, which exist only for New Brunswick, until the FSA boundary file is added.'}</li></ul>
 <h3>Churn model</h3><ul><li>Label: next-3-month parcels below 10% of the trailing 12-month average. Train on snapshots Dec 2025 to Mar 2026, test out-of-time on Jun 2026, score live at Sep 2026.</li>
 <li>Calibrated (isotonic) gradient boosting vs a logistic-regression baseline. Reason codes come from the drop in probability when each driver is reset to a healthy value; each reason maps to an action, ranked by p × revenue × save rate − cost.</li></ul>`;}

function renderAll(){({delivery:renderDelivery,routes:renderRoutes,churn:renderChurn,winback:renderWin,method:renderMethod})[cur]()}
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change',renderAll);
showTab(TABS.some(t=>t[0]===cur)?cur:'delivery');
</script><!-- FILMKIT:BEGIN (story films and motion; generated from filmkit.js) -->
<script>
/* FilmKit: narrated story films on a canvas, plus motion for the dashboard around them.
   Films are scripted scenes in three acts, drawn frame by frame; captions, a browser narrator voice and
   Web Audio sound (no audio files), and an optional .webm export through the artifact's downloads capability.
   Motion: sections rise in, figures count up, bars and charts draw themselves. Both respect reduced motion. */
(function () {
  const FK = window.FilmKit = {};
  const W = 960, H = 540;
  const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
  const out3 = t => 1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3);
  const seg = (t, a, b) => ease((t - a) / (b - a));
  const lerp = (a, b, k) => a + (b - a) * k;
  const reduced = () => { try { return matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (_) { return false; } };

  /* ------------------------------------------------------------ drawing kit handed to every scene */
  function kit(T) {
    const K = { W, H, T, ease, out3, seg, lerp };
    K.font = (size, weight = 600, face = "body") => `${weight} ${size}px ${face === "head" ? T.head : T.body}`;
    K.text = (g, s, x, y, o = {}) => { g.save(); g.globalAlpha *= o.alpha ?? 1; g.fillStyle = o.color || T.ink; g.font = K.font(o.size || 20, o.weight || 600, o.face);
      g.textAlign = o.align || "left"; g.textBaseline = o.base || "alphabetic"; if (o.track) g.letterSpacing = o.track + "px"; g.fillText(s, x, y, o.max || 2000); g.restore(); };
    K.wrap = (g, s, x, y, max, lh, o = {}) => { g.save(); g.font = K.font(o.size || 20, o.weight || 500, o.face); const words = String(s).split(" "); let line = "", n = 0;
      words.forEach(w => { if (g.measureText(line + w).width > max && line) { K.text(g, line.trim(), x, y + n * lh, o); n++; line = ""; } line += w + " "; });
      K.text(g, line.trim(), x, y + n * lh, o); g.restore(); return n + 1; };
    K.rr = (g, x, y, w, h, r) => { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
    K.card = (g, x, y, w, h, o = {}) => { g.save(); g.globalAlpha *= o.alpha ?? 1; if (o.shadow !== false) { g.shadowColor = "rgba(0,0,0,.28)"; g.shadowBlur = 24; g.shadowOffsetY = 8; }
      K.rr(g, x, y, w, h, o.r ?? 14); g.fillStyle = o.fill || T.card; g.fill(); g.shadowColor = "transparent"; if (o.stroke) { g.strokeStyle = o.stroke; g.lineWidth = o.lw || 1.5; g.stroke(); } g.restore(); };
    K.bg = (g, t, a = T.bg[0], b = T.bg[1]) => { const gr = g.createLinearGradient(0, 0, W * .4, H); gr.addColorStop(0, a); gr.addColorStop(1, b); g.fillStyle = gr; g.fillRect(0, 0, W, H);
      const v = g.createRadialGradient(W / 2, H * .45, H * .2, W / 2, H * .5, W * .75); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,.42)"); g.fillStyle = v; g.fillRect(0, 0, W, H);
      g.save(); g.globalAlpha = .06; g.strokeStyle = T.ink; g.lineWidth = 1; for (let i = 0; i < 9; i++) { const y = ((i * 71 + t * 8) % (H + 60)) - 30; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(W * .3, y - 26, W * .6, y + 26, W, y - 8); g.stroke(); } g.restore(); };
    K.num = (v, o = {}) => { const d = o.d ?? 0, s = Math.abs(v).toLocaleString("en-CA", { minimumFractionDigits: d, maximumFractionDigits: d }); return (v < 0 ? "−" : "") + (o.pre || "") + s + (o.suf || ""); };
    K.count = (t, a, b, from, to) => lerp(from, to, out3((t - a) / (b - a)));
    K.big = (g, s, x, y, o = {}) => K.text(g, s, x, y, { size: o.size || 72, weight: 700, face: "head", color: o.color || T.accent, align: o.align || "left", alpha: o.alpha });
    K.label = (g, s, x, y, o = {}) => K.text(g, String(s).toUpperCase(), x, y, { size: o.size || 13, weight: 700, color: o.color || T.muted, align: o.align, alpha: o.alpha, track: 2 });
    K.bar = (g, x, y, w, h, frac, color, track = "rgba(255,255,255,.10)") => { K.rr(g, x, y, w, h, h / 2); g.fillStyle = track; g.fill(); if (frac > 0) { K.rr(g, x, y, Math.max(h, w * Math.min(1, frac)), h, h / 2); g.fillStyle = color; g.fill(); } };
    K.ring = (g, x, y, r, color, a = 1, lw = 2) => { g.save(); g.globalAlpha *= a; g.strokeStyle = color; g.lineWidth = lw; g.beginPath(); g.arc(x, y, Math.max(0, r), 0, 6.283); g.stroke(); g.restore(); };
    K.dot = (g, x, y, r, color, a = 1) => { g.save(); g.globalAlpha *= a; g.fillStyle = color; g.beginPath(); g.arc(x, y, Math.max(0, r), 0, 6.283); g.fill(); g.restore(); };
    K.arc = (g, cx, cy, r, frac, color, lw = 18, track = "rgba(255,255,255,.12)") => { g.save(); g.lineCap = "round"; g.lineWidth = lw; g.strokeStyle = track; g.beginPath(); g.arc(cx, cy, r, Math.PI, 2 * Math.PI); g.stroke();
      if (frac > 0) { g.strokeStyle = color; g.beginPath(); g.arc(cx, cy, r, Math.PI, Math.PI * (1 + Math.min(1, frac))); g.stroke(); } g.restore(); };
    K.check = (g, x, y, s = 1, color = T.good) => { g.save(); g.translate(x, y); g.scale(s, s); K.dot(g, 0, 0, 24, color); g.strokeStyle = "#fff"; g.lineWidth = 5; g.lineCap = "round"; g.lineJoin = "round"; g.beginPath(); g.moveTo(-10, 0); g.lineTo(-3, 8); g.lineTo(11, -8); g.stroke(); g.restore(); };
    K.person = (g, x, y, s = 1, color = T.ink, o = {}) => { g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha *= o.alpha ?? 1; g.fillStyle = color; g.strokeStyle = color; g.lineCap = "round";
      const w = o.walk ? Math.sin(o.walk) * 5 : 0; g.lineWidth = 5; g.beginPath(); g.moveTo(-3, -14); g.lineTo(-5 + w, 0); g.moveTo(3, -14); g.lineTo(5 - w, 0); g.stroke();
      K.rr(g, -8, -34, 16, 22, 7); g.fill(); g.beginPath(); g.arc(0, -42, 7, 0, 6.283); g.fill(); if (o.hat) { g.fillStyle = o.hat; g.beginPath(); g.arc(0, -44, 8, Math.PI, 0); g.fill(); g.fillRect(-10, -45, 20, 3); } g.restore(); };
    K.doc = (g, x, y, w, h, o = {}) => { g.save(); g.globalAlpha *= o.alpha ?? 1; if (o.rot) { g.translate(x + w / 2, y + h / 2); g.rotate(o.rot); g.translate(-x - w / 2, -y - h / 2); }
      g.shadowColor = "rgba(0,0,0,.3)"; g.shadowBlur = 14; g.shadowOffsetY = 4; g.fillStyle = o.fill || "#fbf6ea"; K.rr(g, x, y, w, h, 4); g.fill(); g.shadowColor = "transparent";
      g.fillStyle = o.line || "rgba(60,40,30,.22)"; for (let k = 0; k < (o.lines ?? 6); k++) g.fillRect(x + w * .12, y + h * .2 + k * h * .1, w * (k % 3 === 2 ? .5 : .76), Math.max(2, h * .025));
      if (o.seal) { K.dot(g, x + w * .78, y + h * .82, w * .1, o.seal); K.ring(g, x + w * .78, y + h * .82, w * .07, "rgba(255,255,255,.5)", 1, 1.5); } g.restore(); };
    K.house = (g, x, y, s = 1, color = T.ink, o = {}) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = color; g.globalAlpha *= o.alpha ?? 1; g.fillRect(-16, -22, 32, 22);
      g.beginPath(); g.moveTo(-20, -20); g.lineTo(0, -38); g.lineTo(20, -20); g.closePath(); g.fill(); g.fillStyle = o.door || "rgba(0,0,0,.35)"; g.fillRect(-4, -12, 8, 12); g.restore(); };
    K.mailbox = (g, x, y, s = 1, color = T.accent) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = "rgba(0,0,0,.25)"; g.fillRect(-3, -10, 6, 10); g.fillStyle = color;
      K.rr(g, -26, -58, 52, 48, 6); g.fill(); g.fillStyle = "rgba(255,255,255,.35)"; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) g.fillRect(-22 + c * 11.5, -53 + r * 14, 9, 10); g.restore(); };
    K.phone = (g, x, y, s = 1, color = T.ink, glow = 0, gc = T.accent) => { g.save(); g.translate(x, y); g.scale(s, s);
      if (glow > 0) { const r = g.createRadialGradient(0, -18, 2, 0, -18, 46); r.addColorStop(0, gc); r.addColorStop(1, "rgba(0,0,0,0)"); g.globalAlpha = glow; g.fillStyle = r; g.fillRect(-50, -70, 100, 100); g.globalAlpha = 1; }
      g.fillStyle = color; K.rr(g, -11, -38, 22, 40, 4); g.fill(); g.fillStyle = glow > 0 ? gc : "rgba(255,255,255,.25)"; g.fillRect(-8, -34, 16, 28); g.restore(); };
    K.factory = (g, x, y, s = 1, color = T.ink, o = {}) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = color; g.beginPath(); g.moveTo(-70, 0); g.lineTo(-70, -40); g.lineTo(-40, -58); g.lineTo(-40, -40);
      g.lineTo(-10, -58); g.lineTo(-10, -40); g.lineTo(20, -58); g.lineTo(20, -40); g.lineTo(70, -40); g.lineTo(70, 0); g.closePath(); g.fill(); g.fillRect(40, -86, 12, 48);
      if (o.smoke) { for (let k = 0; k < 4; k++) K.dot(g, 46 + Math.sin(o.smoke + k) * 6 + k * 6, -96 - k * 14 - (o.smoke * 10 % 14), 8 + k * 2, "rgba(220,226,232,.25)"); }
      g.fillStyle = o.win || "rgba(255,255,255,.18)"; for (let k = 0; k < 5; k++) g.fillRect(-60 + k * 26, -28, 16, 12); g.restore(); };
    K.coin = (g, x, y, r = 12, color = T.gold) => { K.dot(g, x, y, r, color); K.ring(g, x, y, r * .68, "rgba(255,255,255,.55)", 1, 1.5); };
    K.pin = (g, x, y, s = 1, color = T.accent) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = color; g.beginPath(); g.arc(0, -18, 10, Math.PI * .85, Math.PI * .15); g.lineTo(0, 0); g.closePath(); g.fill(); K.dot(g, 0, -18, 4, "rgba(255,255,255,.85)"); g.restore(); };
    K.stamp = (g, s, x, y, color, k, rot = -.12) => { if (k <= 0) return; g.save(); g.translate(x, y); g.rotate(rot); const sc = 1 + 1.4 * (1 - out3(k)); g.scale(sc, sc); g.globalAlpha *= Math.min(1, k * 1.6);
      g.font = K.font(24, 800); const w = g.measureText(s).width + 34; g.strokeStyle = color; g.lineWidth = 4; K.rr(g, -w / 2, -24, w, 48, 8); g.stroke(); K.text(g, s, 0, 9, { size: 24, weight: 800, color, align: "center", track: 2 }); g.restore(); };
    K.grid = (g, n, cols, x, y, gap, r, colorFn, alphaFn) => { for (let i = 0; i < n; i++) { const c = i % cols, rw = Math.floor(i / cols); K.dot(g, x + c * gap, y + rw * gap, r, colorFn(i), alphaFn ? alphaFn(i) : 1); } };
    K.rand = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
    return K;
  }

  /* ------------------------------------------------------------ sound: synthesised with Web Audio */
  const SND = { ctx: null, on: true, voice: true };
  try { const s = JSON.parse(localStorage.getItem("fk.sound") || "{}"); SND.on = s.on !== false; SND.voice = s.voice !== false; } catch (_) {}
  function audioInit(T) {
    if (SND.ctx) { if (SND.ctx.state === "suspended") SND.ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    const a = new AC(), out = a.createGain(); out.gain.value = SND.on ? .8 : 0; out.connect(a.destination);
    SND.rec = a.createMediaStreamDestination ? a.createMediaStreamDestination() : null; if (SND.rec) out.connect(SND.rec);
    const buf = a.createBuffer(1, a.sampleRate * 2, a.sampleRate), d = buf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const noise = () => { const s = a.createBufferSource(); s.buffer = buf; s.loop = true; s.start(); return s; };
    const filt = (type, f, q = 1) => { const b = a.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; return b; };
    // a soft pad: root, fifth and octave through a slow low-pass, plus a breath of filtered air
    const padG = a.createGain(); padG.gain.value = 0; const lp = filt("lowpass", 900, .6); lp.connect(padG); padG.connect(out);
    const root = T.root || 196; SND.oscs = [[1, "sine", .5], [1.5, "triangle", .16], [2, "sine", .22], [1.004, "sine", .35]].map(([m, ty, v]) => { const o = a.createOscillator(), g = a.createGain(); o.type = ty; o.frequency.value = root * m; g.gain.value = v; o.connect(g); g.connect(lp); o.start(); return { o, m }; });
    const air = a.createGain(); air.gain.value = 0; const n = noise(), bp = filt("bandpass", 700, .5); n.connect(bp); bp.connect(air); air.connect(out);
    const lfo = a.createOscillator(), lg = a.createGain(); lfo.frequency.value = .08; lg.gain.value = 280; lfo.connect(lg); lg.connect(lp.frequency); lfo.start();
    Object.assign(SND, { ctx: a, out, noise, filt, padG, air, root });
  }
  function tone(f, dur, type = "sine", vol = .18, f2 = null, when = 0) {
    const a = SND.ctx; if (!a) return; const t0 = a.currentTime + when, o = a.createOscillator(), g = a.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t0); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + dur);
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + .012); g.gain.exponentialRampToValueAtTime(.001, t0 + dur);
    o.connect(g); g.connect(SND.out); o.start(t0); o.stop(t0 + dur + .05);
  }
  function burst(type, f, dur, vol = .4) { const a = SND.ctx; if (!a) return; const t0 = a.currentTime, s = SND.noise(), fl = SND.filt(type, f, .7), g = a.createGain();
    g.gain.setValueAtTime(vol, t0); g.gain.exponentialRampToValueAtTime(.001, t0 + dur); s.connect(fl); fl.connect(g); g.connect(SND.out); s.stop(t0 + dur + .05); }
  const CUE = {
    chime: () => [523, 659, 784, 1047].forEach((f, k) => tone(f, .7, "sine", .13, null, k * .11)),
    resolve: () => [392, 494, 587, 784].forEach((f, k) => tone(f, 1.4, "sine", .11, null, k * .09)),
    tick: () => tone(1900, .04, "square", .04),
    pop: () => tone(660, .14, "sine", .16, 990),
    ping: () => { tone(1320, .35, "sine", .12); tone(1980, .25, "sine", .05, null, .03); },
    coin: () => { tone(988, .09, "square", .07); tone(1319, .4, "square", .07, null, .08); },
    whoosh: () => burst("bandpass", 900, 1.1, .3),
    thud: () => { tone(80, .5, "sine", .5, 38); burst("lowpass", 260, .3, .4); },
    stamp: () => { tone(110, .25, "sine", .45, 55); burst("lowpass", 900, .14, .5); },
    page: () => burst("highpass", 2600, .22, .22),
    type: () => { for (let k = 0; k < 6; k++) tone(2200 + k * 40, .025, "square", .03, null, k * .07); },
    rise: () => tone(220, 1.6, "sawtooth", .04, 880),
    drop: () => tone(660, 1.0, "triangle", .08, 160),
    engine: () => { tone(55, 1.4, "sawtooth", .07, 70); burst("lowpass", 180, 1.2, .25); },
  };
  function audioFrame(film, t, playing, prevT) {
    const a = SND.ctx; if (!a) return; const now = a.currentTime, live = playing && SND.on;
    const bed = live ? (film.bed ? film.bed(t) : { pad: .7 }) : {};
    SND.padG.gain.setTargetAtTime((bed.pad ?? .7) * (live ? .11 : 0), now, .4);
    SND.air.gain.setTargetAtTime((bed.air || 0) * .12, now, .3);
    const act = t < film.b[0] ? 0 : t < film.b[1] ? 1 : 2, mul = [1, 0.891, 1.122][act];   // tension in act two, lift in act three
    SND.oscs.forEach(({ o, m }) => o.frequency.setTargetAtTime(SND.root * m * mul, now, .5));
    if (!live) return;
    (film.cues || []).forEach(([c, k]) => { if (prevT < c && t >= c && CUE[k]) CUE[k](); });
    if (bed.tick && Math.floor(t * bed.tick) !== Math.floor(prevT * bed.tick)) CUE.tick();
  }
  function saveSnd() { try { localStorage.setItem("fk.sound", JSON.stringify({ on: SND.on, voice: SND.voice })); } catch (_) {} }

  /* ------------------------------------------------------------ the player */
  const TTS = window.speechSynthesis;
  function pickVoice() { const vs = TTS ? TTS.getVoices() : []; return vs.find(v => /en[-_](CA|GB)/i.test(v.lang) && /natural|google|online/i.test(v.name)) || vs.find(v => /^en/i.test(v.lang)) || null; }

  FK.mount = function (cfg) {
    const T = Object.assign({ ink: "#f4f1ea", muted: "rgba(244,241,234,.66)", card: "rgba(255,255,255,.07)", head: "Georgia, serif", body: "Arial, sans-serif", good: "#3fbf8a", bad: "#e2566b", gold: "#d9b45f", accent: "#d9b45f" }, cfg.theme);
    const K = kit(T), films = cfg.films.map(f => Object.assign({ len: 24, b: [8, 16] }, f));
    const ui = cfg.ui || {};
    const css = `
.fk-section{display:none}
body.fk-on .fk-section{display:block!important}
body.fk-on ${cfg.panels}{display:none!important}
.fk-grid{display:grid;grid-template-columns:minmax(0,1fr) 280px;gap:18px;align-items:start}
@media (max-width:900px){.fk-grid{grid-template-columns:minmax(0,1fr)}}
.fk-stage{background:${ui.surface};border:1px solid ${ui.line};border-radius:${ui.radius || "12px"};padding:12px;min-width:0}
.fk-stage canvas{display:block;width:100%;height:auto;border-radius:${ui.radius || "10px"};background:${T.bg[1]}}
.fk-ctl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px}
.fk-ctl button{font:600 13px ${ui.font || "inherit"};border:1px solid ${ui.line};background:${ui.surface};color:${ui.ink};border-radius:999px;padding:8px 13px;cursor:pointer}
.fk-ctl button.p{background:${ui.accent};border-color:${ui.accent};color:${ui.onAccent || "#fff"}}
.fk-ctl input[type=range]{flex:1 1 160px;min-width:120px;accent-color:${ui.accent}}
.fk-note{font-size:13px;color:${ui.muted};margin:8px 2px 0}
.fk-list{display:grid;gap:10px;min-width:0}
.fk-list button{display:grid;gap:3px;text-align:left;font:inherit;border:1px solid ${ui.line};background:${ui.surface};color:${ui.ink};border-radius:${ui.radius || "12px"};padding:12px 14px;cursor:pointer;transition:transform .2s,box-shadow .2s}
.fk-list button:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(0,0,0,.12)}
.fk-list button[aria-pressed=true]{border-color:${ui.accent};box-shadow:inset 4px 0 0 ${ui.accent}}
.fk-list b{font:600 16px ${ui.head || "inherit"}}
.fk-list span{font-size:12.5px;color:${ui.muted}}
.fk-acts{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 14px}
.fk-acts i{font:700 11px/1 ${ui.font || "inherit"};letter-spacing:.12em;text-transform:uppercase;padding:6px 9px;border-radius:999px;font-style:normal;color:#fff}
`;
    const st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

    const sec = document.createElement("section"); sec.id = "films"; sec.className = "fk-section " + (cfg.sectionClass || "");
    sec.innerHTML = `${cfg.head}
<div class="fk-acts">${T.acts.map((a, k) => `<i style="background:${T.actColors[k]}">${k + 1} · ${a}</i>`).join("")}</div>
<div class="fk-grid"><div class="fk-stage"><canvas width="${W}" height="${H}" aria-label="Story film"></canvas>
<div class="fk-ctl"><button class="p" data-a="play">▶ Play</button><button data-a="restart">⟲ Restart</button><input type="range" min="0" max="1000" value="0" aria-label="Film position">
<button data-a="sound" aria-pressed="true"></button><button data-a="voice" aria-pressed="true"></button><button data-a="save" hidden>Save as video</button></div>
<p class="fk-note"></p></div><div class="fk-list"></div></div>`;
    cfg.before ? cfg.parent.insertBefore(sec, cfg.before) : cfg.parent.appendChild(sec);
    const cv = sec.querySelector("canvas"), g = cv.getContext("2d"), seek = sec.querySelector("input"), note = sec.querySelector(".fk-note"), list = sec.querySelector(".fk-list");
    const btn = a => sec.querySelector(`[data-a="${a}"]`);
    let film = films[0], ft = 0, playing = false, last = 0, prevT = 0, spoken = -1, recording = false, raf = 0;

    function paintCtl() { btn("play").textContent = playing ? "❚❚ Pause" : "▶ Play"; btn("sound").textContent = SND.on ? "🔊 Sound" : "🔇 Sound off"; btn("sound").setAttribute("aria-pressed", SND.on);
      btn("voice").textContent = SND.voice ? "🗣 Narrator" : "🤐 Narrator off"; btn("voice").setAttribute("aria-pressed", SND.voice); if (!TTS) { btn("voice").disabled = true; btn("voice").title = "This browser has no speech voice"; } }
    function listFilms() { list.innerHTML = films.map(f => `<button data-f="${f.id}" aria-pressed="${f === film}"><b>${f.title}</b><span>${f.sub}</span></button>`).join("");
      list.querySelectorAll("button").forEach(b => b.onclick = () => choose(b.dataset.f, true)); note.textContent = `${film.title}: ${film.len} seconds in three acts.`; }
    function frame() {
      const t = Math.min(ft, film.len - .001), a = t < film.b[0] ? 0 : t < film.b[1] ? 1 : 2;
      g.save(); g.clearRect(0, 0, W, H); film.draw(g, t, K); g.restore();
      // dip between acts
      const d = Math.min(...[0, ...film.b].map(b => Math.abs(t - b))); if (d < .35) { g.fillStyle = `rgba(0,0,0,${.45 * (1 - d / .35)})`; g.fillRect(0, 0, W, H); }
      // title strip
      g.save(); const tg = g.createLinearGradient(0, 0, 0, 64); tg.addColorStop(0, "rgba(0,0,0,.55)"); tg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = tg; g.fillRect(0, 0, W, 64);
      K.label(g, T.brand, 22, 30, { color: T.accent, size: 12 }); K.text(g, film.title, 22, 52, { size: 19, face: "head", color: T.ink, weight: 600 }); g.restore();
      // caption band
      g.save(); const cg = g.createLinearGradient(0, H - 120, 0, H); cg.addColorStop(0, "rgba(0,0,0,0)"); cg.addColorStop(.35, "rgba(0,0,0,.62)"); cg.addColorStop(1, "rgba(0,0,0,.78)"); g.fillStyle = cg; g.fillRect(0, H - 120, W, 120);
      const chipW = 30 + T.acts[a].length * 9.5; K.rr(g, 22, H - 86, chipW, 24, 12); g.fillStyle = T.actColors[a]; g.fill(); K.text(g, T.acts[a].toUpperCase(), 22 + chipW / 2, H - 69, { size: 12, weight: 800, color: "#fff", align: "center", track: 1.5 });
      const ca = Math.min(1, (t - [0, ...film.b][a]) / .5); K.wrap(g, film.acts[a], 34 + chipW, H - 68, W - 70 - chipW, 24, { size: 17, weight: 500, color: T.ink, alpha: ca }); g.restore();
      // progress with act marks
      g.fillStyle = "rgba(255,255,255,.14)"; g.fillRect(0, H - 4, W, 4); g.fillStyle = T.actColors[a]; g.fillRect(0, H - 4, W * t / film.len, 4);
      film.b.forEach(b => { g.fillStyle = "rgba(0,0,0,.6)"; g.fillRect(W * b / film.len - 1, H - 4, 2, 4); });
      seek.value = Math.round(1000 * t / film.len);
    }
    function narrate(a) { if (!TTS || !SND.voice || recording) return; TTS.cancel();
      const u = new SpeechSynthesisUtterance((a === 0 ? film.title + ". " : "") + (film.say ? film.say[a] : film.acts[a])); const v = pickVoice(); if (v) u.voice = v; u.lang = v ? v.lang : "en-CA"; u.rate = 1; TTS.speak(u); }
    function hush() { if (TTS) TTS.cancel(); spoken = -1; }
    function loop(ts) {
      if (playing) { let nt = ft + Math.min(.1, (ts - last) / 1000);
        const bound = [...film.b, film.len].find(b => ft < b) || film.len;
        if (TTS && SND.voice && !recording && TTS.speaking && nt >= bound - .04) nt = Math.max(ft, bound - .04);   // hold while the narrator finishes
        ft = nt; if (ft >= film.len) { ft = film.len; playing = false; paintCtl(); }
        const a = ft < film.b[0] ? 0 : ft < film.b[1] ? 1 : 2; if (playing && a !== spoken) { spoken = a; narrate(a); } }
      last = ts; const t = Math.min(ft, film.len - .001); frame(); audioFrame(film, t, playing, prevT); prevT = t;
      raf = document.body.classList.contains("fk-on") ? requestAnimationFrame(loop) : 0; if (!raf) { pause(); }
    }
    function run() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(loop); } }
    function play() { audioInit(T); if (ft >= film.len) { ft = 0; prevT = 0; } playing = true; paintCtl(); run(); }
    function pause() { playing = false; hush(); if (SND.ctx) audioFrame(film, ft, false, ft); paintCtl(); }
    function choose(id, autoplay) { hush(); film = films.find(f => f.id === id) || films[0]; ft = 0; prevT = 0; listFilms(); frame(); if (autoplay && !reduced()) play(); else pause(); }
    btn("play").onclick = () => playing ? pause() : play();
    btn("restart").onclick = () => { hush(); ft = 0; prevT = 0; play(); };
    seek.oninput = () => { pause(); ft = film.len * seek.value / 1000; prevT = ft; frame(); };
    btn("sound").onclick = () => { audioInit(T); SND.on = !SND.on; if (SND.out) SND.out.gain.setTargetAtTime(SND.on ? .8 : 0, SND.ctx.currentTime, .05); saveSnd(); paintCtl(); };
    btn("voice").onclick = () => { SND.voice = !SND.voice; if (!SND.voice) hush(); saveSnd(); paintCtl(); };
    if (TTS) TTS.getVoices();
    // video export only where the page can hand a file to the viewer
    (async () => { try { const dl = window.claude && await window.claude.use("downloads"); if (!dl || !cv.captureStream || typeof MediaRecorder === "undefined") return; const b = btn("save"); b.hidden = false;
      b.onclick = async () => { audioInit(T); const stream = cv.captureStream(30); if (SND.rec && SND.on) SND.rec.stream.getAudioTracks().forEach(tr => stream.addTrack(tr));
        const type = ["video/webm;codecs=vp9,opus", "video/webm;codecs=vp8,opus", "video/webm"].find(m => MediaRecorder.isTypeSupported(m)); const rec = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 5e6 }), chunks = [];
        rec.ondataavailable = e => e.data.size && chunks.push(e.data); const done = new Promise(r => rec.onstop = r);
        hush(); recording = true; ft = 0; prevT = 0; play(); b.disabled = true; rec.start(250); note.textContent = "Recording the picture and sound. The narrator voice comes from your browser and can't be recorded.";
        const tk = setInterval(() => { b.textContent = `Recording… ${Math.max(0, Math.ceil(film.len - ft))} s`; if (ft >= film.len || !playing) { clearInterval(tk); rec.stop(); } }, 200);
        await done; recording = false; b.disabled = false; b.textContent = "Save as video";
        try { await dl.save({ filename: `${cfg.slug}-${film.id}.webm`, data: new Blob(chunks, { type: "video/webm" }) }); note.textContent = "Video saved."; }
        catch (e) { note.textContent = e && e.code === "declined" ? "Save cancelled." : "Couldn't save the video here."; } }; } catch (_) {} })();

    // the tab: opening it hides the app's own panels without touching the app's own tab logic
    const item = cfg.makeTab(); cfg.nav.appendChild(item);
    function open(push) { document.body.classList.add("fk-on"); cfg.activate(item, true); cfg.others().forEach(o => cfg.activate(o, false));
      if (push) { try { history.replaceState(null, "", "#films"); } catch (_) {} } if (!raf) { listFilms(); paintCtl(); frame(); } run(); FK.reveal && FK.reveal(sec);
      sec.scrollIntoView && cfg.scroll !== false && window.scrollY > (cfg.nav.getBoundingClientRect().top + window.scrollY) && cfg.nav.scrollIntoView({ block: "start" }); }
    function close() { if (!document.body.classList.contains("fk-on")) return; document.body.classList.remove("fk-on"); cfg.activate(item, false); pause(); }
    item.addEventListener("click", e => { e.preventDefault(); e.stopPropagation(); open(true); });
    cfg.nav.addEventListener("click", e => { if (!item.contains(e.target) && e.target.closest(cfg.tabSel)) close(); }, true);
    addEventListener("hashchange", () => location.hash === "#films" ? open(false) : close());
    paintCtl(); listFilms(); frame();
    if (location.hash === "#films") setTimeout(() => open(false), 0);
    FK.open = open; FK.close = close;
  };

  /* ------------------------------------------------------------ motion for the dashboard itself */
  FK.motion = function (cfg) {
    if (reduced() || !Element.prototype.animate) return;
    const E = "cubic-bezier(.2,.7,.2,1)", seen = new WeakMap();
    const parseNum = s => { const m = String(s).match(/^([^\d−-]{0,3})([−-]?)(\d[\d,]*\.?\d*)(\D{0,14})$/); if (!m) return null;
      const raw = m[3].replace(/,/g, ""), d = (raw.split(".")[1] || "").length; return { pre: m[1] + (m[2] ? "−" : ""), v: parseFloat(raw), d, comma: m[3].includes(","), suf: m[4] }; };
    function countUp(el, delay) { const txt = el.textContent.trim(); if (seen.get(el) === txt || el.children.length > 1) return; const p = parseNum(txt); if (!p || !isFinite(p.v) || p.v === 0) return;
      seen.set(el, txt); const t0 = performance.now() + delay, dur = 1100; let wrote = el.textContent;
      const step = now => { if (el.textContent !== wrote) return;                // the app changed it meanwhile: leave its value alone
        const k = out3((now - t0) / dur); if (now < t0) return requestAnimationFrame(step); const v = p.v * k;
        wrote = el.textContent = k < 1 ? p.pre + (p.comma ? v.toLocaleString("en", { minimumFractionDigits: p.d, maximumFractionDigits: p.d }) : v.toFixed(p.d)) + p.suf : txt; if (k < 1) requestAnimationFrame(step); };
      requestAnimationFrame(step); }
    function grow(el, axis, delay) { const o = { x: "left center", xr: "right center", y: "center bottom" }[axis];
      el.animate([{ transform: axis === "y" ? "scaleY(0)" : "scaleX(0)", transformOrigin: o }, { transform: "none", transformOrigin: o }], { duration: 900, delay, easing: E, fill: "backwards" }); }
    const recent = new WeakMap();
    function drawSvg(svg, delay) { const now = performance.now(); if (now - (recent.get(svg) || -1e9) < 500) return; recent.set(svg, now); const els = svg.querySelectorAll("rect,path,line,polyline,circle,polygon"); if (els.length > 700) { svg.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 700, delay, easing: E, fill: "backwards" }); return; }
      let i = 0; els.forEach(el => { const cs = getComputedStyle(el), d = delay + Math.min(600, i++ * 8), tag = el.tagName.toLowerCase(); el.style.transformBox = "fill-box";
        const fill = cs.fill && cs.fill !== "none" && cs.fillOpacity !== "0", stroke = cs.stroke && cs.stroke !== "none";
        if (tag === "rect" && fill) { const b = el.getBBox(); if (b.width < 2 || b.height < 2 || b.width > svg.viewBox.baseVal.width * .9 && b.height > svg.viewBox.baseVal.height * .9) return; grow(el, b.width > b.height * 1.6 ? "x" : "y", d); }
        else if ((tag === "path" || tag === "polyline" || tag === "line") && stroke && !fill && el.getTotalLength) { const L = el.getTotalLength(); if (L < 4) return; el.animate([{ strokeDasharray: L, strokeDashoffset: L }, { strokeDasharray: L, strokeDashoffset: 0 }], { duration: 1300, delay: d, easing: E, fill: "backwards" }); }
        else if (tag === "circle") { el.style.transformOrigin = "center"; el.animate([{ transform: "scale(0)", opacity: 0 }, { transform: "none", opacity: 1 }], { duration: 650, delay: d + 200, easing: "cubic-bezier(.3,1.5,.5,1)", fill: "backwards" }); }
        else el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 700, delay: d, easing: E, fill: "backwards" }); }); }
    function animate(root) {
      if (!root || root.offsetParent === null && root !== document.body) return;
      let k = 0; root.querySelectorAll(cfg.cards).forEach(el => { if (el.offsetParent === null) return; el.animate([{ opacity: 0, transform: "translateY(14px)" }, { opacity: 1, transform: "none" }], { duration: 650, delay: Math.min(500, k++ * 60), easing: E, fill: "backwards" }); });
      if (cfg.counters) root.querySelectorAll(cfg.counters).forEach((el, i) => countUp(el, 120 + i * 70));
      (cfg.grow || []).forEach(([sel, axis]) => root.querySelectorAll(sel).forEach((el, i) => grow(el, axis, 150 + Math.min(500, i * 25))));
      if (cfg.svgs !== false) root.querySelectorAll(cfg.svgs || "svg").forEach((s, i) => { if (s.closest(".fk-section") || s.getBBox && s.clientWidth < 40) return; drawSvg(s, 150 + i * 90); });
    }
    FK.count = root => cfg.counters && root.querySelectorAll(cfg.counters).forEach((el, i) => countUp(el, i * 70));
    FK.reveal = root => { root.animate([{ opacity: 0, transform: "translateY(10px)" }, { opacity: 1, transform: "none" }], { duration: 500, easing: E }); };
    const panels = () => [...document.querySelectorAll(cfg.panels)];
    const visible = el => el.offsetParent !== null || getComputedStyle(el).display !== "none" && !el.hidden;
    const shownBefore = new WeakMap();
    const check = () => panels().forEach(p => { const v = visible(p); if (v && !shownBefore.get(p)) { animate(p); p.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 420, easing: E }); } shownBefore.set(p, v); });
    // panels switching, and charts redrawn inside the visible panel (filters, form changes)
    new MutationObserver(ms => { if (ms.some(m => m.type === "attributes")) setTimeout(check, 0); }).observe(document.querySelector(cfg.root || "main"), { attributes: true, attributeFilter: ["hidden", "class", "style", "aria-hidden"], subtree: true });
    let pend = new Set(), timer = 0;
    new MutationObserver(ms => { ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType === 1 && !n.closest(".fk-section") && visible(n)) pend.add(n); }));
      if (pend.size && !timer) timer = setTimeout(() => { const ns = [...pend]; pend = new Set(); timer = 0;
        const svgSel = cfg.svgs === false ? null : cfg.svgs || "svg";
        ns.filter(n => !ns.some(o => o !== n && o.contains(n))).forEach(n => { if (svgSel && n.matches && n.matches(svgSel)) drawSvg(n, 0); else { (cfg.grow || []).forEach(([sel, axis]) => n.querySelectorAll && n.querySelectorAll(sel).forEach((el, i) => grow(el, axis, Math.min(400, i * 20)))); svgSel && n.querySelectorAll && n.querySelectorAll(svgSel).forEach(s => drawSvg(s, 0)); if (cfg.counters && n.querySelectorAll) n.querySelectorAll(cfg.counters).forEach((el, i) => countUp(el, i * 50)); } }); }, 30); })
      .observe(document.querySelector(cfg.root || "main"), { childList: true, subtree: true });
    // header figures and the first panel
    if (cfg.header) document.querySelectorAll(cfg.header).forEach((el, i) => countUp(el, 300 + i * 120));
    setTimeout(() => { panels().forEach(p => shownBefore.set(p, false)); check(); }, 0);
  };
})();

</script>
<script>
/* Story films: Canada Post Turnaround Analytics */
(function () {
  const P = { indigo: "#3B4A9C", indigoL: "#8F9CF0", coral: "#EE8A6C", coralD: "#D4603F", gold: "#D9B45F", good: "#5FBF8A", goodD: "#2F7D55", cream: "#F7F2E7", dim: "rgba(247,242,231,.18)" };
  const theme = { brand: "Canada Post Turnaround Analytics", bg: ["#1E2350", "#0B0E2A"], ink: P.cream, muted: "rgba(247,242,231,.66)", accent: P.coral, good: P.good, bad: P.coral, gold: P.gold,
    card: "rgba(255,255,255,.06)", head: "'Playfair Display', Georgia, serif", body: "'Source Sans 3', 'Segoe UI', sans-serif", root: 155.6,
    acts: ["The route", "The change", "The payoff"], actColors: [P.indigo, P.coralD, P.goodD] };
  const env = (g, K, x, y, s = 1, a = 1) => { g.save(); g.globalAlpha *= a; g.translate(x, y); g.scale(s, s); g.fillStyle = P.cream; g.fillRect(-9, -6, 18, 12); g.strokeStyle = P.coralD; g.lineWidth = 1.4; g.beginPath(); g.moveTo(-9, -6); g.lineTo(0, 1); g.lineTo(9, -6); g.stroke(); g.restore(); };
  const street = (g, K, a) => { g.save(); g.globalAlpha = a; g.fillStyle = "#2a2f5e"; g.fillRect(0, 318, 960, 46); g.strokeStyle = "rgba(247,242,231,.4)"; g.setLineDash([22, 18]); g.lineWidth = 2; g.beginPath(); g.moveTo(0, 341); g.lineTo(960, 341); g.stroke(); g.setLineDash([]);
    g.fillStyle = "#353b70"; g.fillRect(0, 300, 960, 18); g.restore(); };
  const HX = k => 120 + k * 76;

  const f1 = { id: "door", title: "Door to door", sub: "4.0M addresses still get mail at the door",
    acts: ["Every day a letter carrier walks to each door. 4.0 million of Canada's 14.8 million delivery points still get mail this way.",
      "Community mailboxes move that walk to the resident. On real streets in Calgary, Regina and Montreal, the average walk is 94 to 116 metres.",
      "Daily delivery cost falls 78 to 82% in those neighbourhoods. Nationally, the model puts the saving at $487 million a year."],
    say: ["Every day a letter carrier walks to each door. 4 million of Canada's 14.8 million delivery points still get mail this way.",
      "Community mailboxes move that walk to the resident. On real streets in Calgary, Regina and Montreal, the average walk is 94 to 116 metres.",
      "Daily delivery cost falls 78 to 82 percent in those neighbourhoods. Nationally, the model puts the saving at 487 million dollars a year."],
    cues: [[1, "tick"], [1.8, "tick"], [2.6, "tick"], [3.4, "tick"], [4.2, "tick"], [5, "tick"], [8.6, "pop"], [9.4, "whoosh"], [16.4, "rise"], [18.6, "coin"], [19.4, "coin"], [21.4, "resolve"]],
    bed: t => ({ pad: .72, air: .22 }),
    draw(g, t, K) { K.bg(g, t); const a0 = t < 16.4 ? 1 : 1 - K.seg(t, 16.4, 17);
      if (a0 > 0) { street(g, K, a0);
        for (let k = 0; k < 10; k++) K.house(g, HX(k), 300, 1.35, k % 3 ? "#4b54a0" : "#5a62ad", { alpha: a0, door: "rgba(212,96,63,.8)" });
        if (t < 8.5) { const p = Math.max(0, (t - .6) / 7.4) * 10, k = Math.min(9, Math.floor(p)), f = p - Math.floor(p), x = HX(k) + (f < .5 ? 0 : (f - .5) * 2 * 76);
          const y = 330 - Math.sin(Math.min(1, f * 2) * Math.PI) * 26; K.person(g, x, y, 1.05, P.coral, { walk: t * 10, hat: P.indigo, alpha: a0 });
          for (let j = 0; j < 10; j++) if (p > j + .25) env(g, K, HX(j), 270, .8, a0); }
        if (t >= 8.5) { const b = K.seg(t, 8.5, 9.3); K.mailbox(g, 880, 318, 1.15 * b, P.coralD);
          for (let j = 0; j < 10; j++) { const m = K.seg(t, 9.4 + j * .12, 10.6 + j * .12); if (m < 1) env(g, K, K.lerp(HX(j), 880, m), 270 - Math.sin(m * Math.PI) * 60, .8, a0); }
          g.save(); g.globalAlpha = a0 * K.seg(t, 11, 12); g.setLineDash([4, 6]); g.strokeStyle = P.gold; g.lineWidth = 2; [6, 7, 8, 9].forEach(j => { g.beginPath(); g.moveTo(HX(j), 312); g.quadraticCurveTo((HX(j) + 880) / 2, 296, 870, 312); g.stroke(); }); g.restore();
          K.text(g, "94–116 m", 760, 230, { size: 30, face: "head", weight: 700, color: P.gold, alpha: a0 * K.seg(t, 11.6, 12.4) }); K.text(g, "average walk to the box", 760, 254, { size: 15, color: P.cream, alpha: a0 * K.seg(t, 11.6, 12.4) }); }
        if (t < 8.5) { K.big(g, K.count(t, .6, 5, 0, 4).toFixed(1) + "M", 110, 170, { size: 84, color: P.cream, alpha: a0 }); K.text(g, "of 14.8M delivery points get door-to-door mail", 114, 200, { size: 17, color: theme.muted, alpha: a0 }); } }
      if (t >= 16.4) { const a = K.seg(t, 16.6, 17.4);
        K.label(g, "Daily delivery cost, case-study neighbourhoods", 120, 140, { alpha: a, color: P.cream });
        const r = K.seg(t, 17.4, 19.6); K.text(g, "Door to door", 120, 186, { size: 16, color: P.cream, alpha: a }); K.bar(g, 120, 196, 420, 26, 1, "rgba(247,242,231,.5)");
        K.text(g, "Community mailboxes", 120, 256, { size: 16, color: P.cream, alpha: a }); K.bar(g, 120, 266, 420, 26, 1 - .8 * r, P.good);
        K.text(g, "−" + Math.round(78 * r) + " to " + Math.round(82 * r) + "%", 120 + 420 * (1 - .8 * r) + 16, 286, { size: 22, face: "head", weight: 700, color: P.good, alpha: a * r });
        K.card(g, 620, 140, 280, 200, { alpha: K.seg(t, 18.4, 19.2), fill: "rgba(11,14,42,.85)", stroke: "rgba(238,138,108,.5)" });
        K.big(g, "$" + Math.round(K.count(t, 18.6, 20.6, 0, 487)) + "M", 760, 236, { size: 64, align: "center", color: P.coral, alpha: K.seg(t, 18.4, 19.2) });
        K.text(g, "a year, nationally", 760, 266, { size: 16, align: "center", color: P.cream, alpha: K.seg(t, 18.4, 19.2) });
        K.text(g, "Government estimate: close to $400M", 760, 304, { size: 13, align: "center", color: theme.muted, alpha: K.seg(t, 19.4, 20) }); }
    } };

  const f2 = { id: "waves", title: "Three waves", sub: "83,700 mailbox sites; $719M paid back in 1.5 years",
    acts: ["Converting 4 million addresses takes 83,700 mailbox sites, rolled out in three waves of about 1.33 million addresses each.",
      "The highest-priority areas go first: the biggest savings, the fewest accommodation requests and no equity flag.",
      "One-time capital of $719 million pays back in about a year and a half."],
    say: ["Converting 4 million addresses takes 83,700 mailbox sites, rolled out in three waves of about 1.33 million addresses each.",
      "The highest-priority areas go first: the biggest savings, the fewest accommodation requests, and no equity flag.",
      "One-time capital of 719 million dollars pays back in about a year and a half."],
    cues: [[1, "ping"], [3.4, "ping"], [5.8, "ping"], [8.6, "whoosh"], [10, "pop"], [11.2, "pop"], [12.4, "pop"], [16.4, "rise"], [20, "chime"], [21.6, "resolve"]],
    bed: t => ({ pad: .78, air: .12 }),
    draw(g, t, K) { K.bg(g, t); const cols = 22, rows = 10, x0 = 80, y0 = 120, s = 22;
      if (t < 16.4) { const a = 1 - K.seg(t, 15.7, 16.4), prio = K.seg(t, 8.8, 10.4);
        for (let i = 0; i < cols * rows; i++) { const c = i % cols, r = Math.floor(i / cols), sc = K.rand(i * 2.3), w = sc < .33 ? 0 : sc < .66 ? 1 : 2, on = K.seg(t, .8 + w * 2.4 + K.rand(i) * 1.2, 1.4 + w * 2.4 + K.rand(i) * 1.2);
          const col = [P.indigoL, P.coral, P.gold][w], x = x0 + c * s, y = y0 + r * s;
          g.save(); g.globalAlpha = a * (.25 + .75 * on) * (t > 8.8 ? 1 - .55 * prio * (w ? 1 : 0) : 1); g.fillStyle = on > 0 ? col : P.dim; K.rr(g, x, y, s - 4, s - 4, 3); g.fill(); g.restore(); }
        const lg = a * (1 - K.seg(t, 8.6, 9.4));
        ["Wave 1", "Wave 2", "Wave 3"].forEach((l, k) => { const r = K.seg(t, 1 + k * 2.4, 2 + k * 2.4); K.dot(g, 620, 160 + k * 46, 8, [P.indigoL, P.coral, P.gold][k], lg * r);
          K.text(g, l + " · ≈1.33M addresses", 640, 166 + k * 46, { size: 17, color: P.cream, alpha: lg * r }); });
        K.big(g, Math.round(K.count(t, .8, 7.4, 0, 83700)).toLocaleString("en"), 620, 340, { size: 52, color: P.coral, alpha: lg }); K.text(g, "community mailbox sites", 622, 366, { size: 16, color: P.cream, alpha: lg });
        if (t > 9.6) [["Biggest savings", "↑"], ["Fewest accommodation requests", "↓"], ["No equity flag", "✓"]].forEach(([l, ic], k) => { const r = K.seg(t, 10 + k * 1.2, 10.8 + k * 1.2);
          K.card(g, 600, 140 + k * 64, 300, 50, { alpha: a * r, fill: "rgba(11,14,42,.9)", stroke: "rgba(143,156,240,.5)", r: 25 });
          K.text(g, ic, 626, 172 + k * 64, { size: 20, weight: 700, color: P.gold, alpha: a * r }); K.text(g, l, 652, 171 + k * 64, { size: 16, color: P.cream, alpha: a * r }); }); }
      if (t >= 16.4) { const a = K.seg(t, 16.4, 17.2), X = v => 140 + v * 230, Y = v => 380 - v * .16;
        K.label(g, "Cumulative savings vs one-time capital", 140, 128, { alpha: a, color: P.cream });
        g.save(); g.globalAlpha = a; g.strokeStyle = "rgba(247,242,231,.35)"; g.lineWidth = 1; g.beginPath(); g.moveTo(140, 380); g.lineTo(860, 380); g.stroke();
        [0, 1, 2, 3].forEach(y => K.text(g, y + " yr", X(y), 404, { size: 13, align: "center", color: theme.muted, alpha: a }));
        g.setLineDash([8, 6]); g.strokeStyle = P.coral; g.lineWidth = 2.5; g.beginPath(); g.moveTo(140, Y(719)); g.lineTo(140 + 690 * K.seg(t, 16.8, 18), Y(719)); g.stroke(); g.setLineDash([]);
        const r = K.seg(t, 17.6, 20.4); g.strokeStyle = P.good; g.lineWidth = 4; g.beginPath(); g.moveTo(X(0), Y(0)); g.lineTo(X(3 * r), Y(487 * 3 * r)); g.stroke(); g.restore();
        K.text(g, "Capital $719M", 864, Y(719) - 10, { size: 15, align: "right", color: P.coral, alpha: a, weight: 700 });
        K.text(g, "Savings $487M a year", X(3 * r) - 6, Y(487 * 3 * r) - 10, { size: 15, align: "right", color: P.good, alpha: a * r, weight: 700 });
        if (t > 20) { const k = K.seg(t, 20, 20.6); K.ring(g, X(1.48), Y(719), 14 * k, P.gold, 1, 3); K.text(g, "paid back in ≈1.5 years", X(1.48), Y(719) - 26, { size: 20, face: "head", weight: 700, align: "center", color: P.gold, alpha: k }); } }
    } };

  const f3 = { id: "winback", title: "Win back the parcels", sub: "Call the riskiest 10%, reach 77% of leavers",
    acts: ["In 2025 parcel volume fell by 79 million pieces, a third, as business shippers moved to other carriers during the labour disruption.",
      "A churn model scores every business customer. Calling the riskiest 10% reaches 77% of those about to leave. These customers are simulated.",
      "Each call carries a retention offer matched to why that customer is drifting, from a sales list ranked by expected value."],
    say: ["In 2025, parcel volume fell by 79 million pieces, a third, as business shippers moved to other carriers during the labour disruption.",
      "A churn model scores every business customer. Calling the riskiest 10 percent reaches 77 percent of those about to leave. These customers are simulated.",
      "Each call carries a retention offer matched to why that customer is drifting, from a sales list ranked by expected value."],
    cues: [[.6, "drop"], [8.6, "whoosh"], [10.6, "rise"], [12.8, "ping"], [16.6, "ping"], [17.8, "ping"], [19, "ping"], [21.4, "resolve"]],
    bed: t => ({ pad: .76, air: .15, tick: t < 7 ? 3 : 0 }),
    draw(g, t, K) { K.bg(g, t);
      if (t < 8.5) { const a = 1 - K.seg(t, 7.7, 8.4);
        g.save(); g.globalAlpha = a; g.fillStyle = "#2a2f5e"; g.fillRect(60, 330, 840, 14); g.restore();
        K.card(g, 70, 230, 150, 100, { alpha: a, fill: P.coralD, r: 6 }); K.text(g, "POST", 145, 290, { size: 22, weight: 800, align: "center", color: "#fff", alpha: a, track: 3 });
        K.card(g, 740, 230, 150, 100, { alpha: a, fill: "#5a5f7d", r: 6 }); K.text(g, "OTHER CARRIERS", 815, 286, { size: 13, weight: 700, align: "center", color: "#fff", alpha: a });
        for (let i = 0; i < 14; i++) { const p = ((t * .32 + i / 14) % 1); if (t < .6) break; const x = 230 + p * 500; K.card(g, x, 300 - (i % 2) * 18, 26, 22, { alpha: a * Math.min(1, p * 6) * Math.min(1, (1 - p) * 6), fill: "#c9a46a", r: 3, shadow: false }); }
        K.big(g, "−" + Math.round(K.count(t, .6, 5, 0, 79)) + "M", 480, 200, { size: 80, align: "center", color: P.coral, alpha: a }); K.text(g, "parcels in 2025 (−32.6%)", 480, 228, { size: 17, align: "center", color: P.cream, alpha: a }); }
      if (t >= 8.5 && t < 16.4) { const a = K.seg(t, 8.5, 9.2) * (1 - K.seg(t, 15.7, 16.4)), X = v => 120 + v * 360, Y = v => 400 - v * 260;
        g.save(); g.globalAlpha = a; g.strokeStyle = "rgba(247,242,231,.35)"; g.beginPath(); g.moveTo(X(0), Y(0)); g.lineTo(X(1), Y(0)); g.moveTo(X(0), Y(0)); g.lineTo(X(0), Y(1)); g.stroke();
        g.setLineDash([5, 6]); g.beginPath(); g.moveTo(X(0), Y(0)); g.lineTo(X(1), Y(1)); g.stroke(); g.setLineDash([]);
        const r = K.seg(t, 10.6, 13); g.strokeStyle = P.coral; g.lineWidth = 3.5; g.beginPath(); for (let k = 0; k <= 60 * r; k++) { const x = k / 60, y = Math.min(1, 1 - Math.pow(1 - x, 13.5)); k ? g.lineTo(X(x), Y(y)) : g.moveTo(X(x), Y(y)); } g.stroke(); g.restore();
        K.text(g, "share of customers called →", X(1), 426, { size: 13, align: "right", color: theme.muted, alpha: a }); K.text(g, "leavers reached", X(0) + 8, Y(1) - 8, { size: 13, color: theme.muted, alpha: a });
        if (t > 12.8) { const k = K.seg(t, 12.8, 13.4); K.dot(g, X(.1), Y(.77), 8 * k, P.gold); K.text(g, "10% called → 77% reached", X(.1) + 16, Y(.77) - 10, { size: 18, weight: 700, color: P.gold, alpha: k }); }
        for (let i = 0; i < 120; i++) { const c = i % 12, rw = Math.floor(i / 12), risky = i < 12; K.dot(g, 600 + c * 24, 150 + rw * 24, 7, risky && t > 10 ? P.coral : P.dim, a); }
        K.label(g, "Customers, ranked by risk", 600, 130, { alpha: a, color: P.cream }); K.text(g, "AUC 0.89 out of time", 600, 420, { size: 14, color: theme.muted, alpha: a }); }
      if (t >= 16.4) { const a = K.seg(t, 16.4, 17.2);
        K.label(g, "Today's call list", 140, 132, { alpha: a, color: P.coral });
        [["Volume falling three months running", "Account review + volume pricing"], ["Late deliveries during the strike", "On-time commitment"], ["Price-sensitive after the January increase", "Rate offer"]].forEach(([why, off], k) => {
          const r = K.seg(t, 16.6 + k * 1.2, 17.6 + k * 1.2), y = 150 + k * 82; K.card(g, 140 + (1 - r) * 200, y, 680, 66, { alpha: a * r, fill: "rgba(11,14,42,.88)", stroke: "rgba(238,138,108,.4)" });
          K.phone(g, 176 + (1 - r) * 200, y + 52, .9, P.cream, r < 1 ? .9 : .35 + .2 * Math.sin(t * 8), P.coral);
          K.text(g, why, 210 + (1 - r) * 200, y + 28, { size: 16, color: P.cream, alpha: a * r, weight: 600 }); K.text(g, "→ " + off, 210 + (1 - r) * 200, y + 50, { size: 15, color: P.good, alpha: a * r }); }); }
    } };

  window.CPOST_FILMS = { theme, films: [f1, f2, f3] };
})();

</script>
<script>
/* wiring: films tab and motion for Canada Post Turnaround Analytics */
(function () {
  const nav = document.getElementById("tabs");
  FilmKit.motion({ root: "main", panels: "main section:not(.fk-section)", cards: ".tile,.card,.banner", counters: ".tile .v", svgs: false });
  FilmKit.mount(Object.assign({}, window.CPOST_FILMS, {
    slug: "canada-post", nav, tabSel: "button", panels: "main section:not(.fk-section)", parent: document.querySelector("main"), scroll: false,
    head: `<h2>Story films</h2><p class="sub">Three short films, each in three acts: the route as it runs today, the change, and what it saves or wins back. Play them with sound and a narrator.</p>`,
    makeTab: () => { const b = document.createElement("button"); b.dataset.t = "films"; b.textContent = "Story films"; return b; },
    activate: (el, on) => el.setAttribute("aria-selected", on ? "true" : "false"),
    others: () => [...nav.querySelectorAll("button:not([data-t=films])")],
    ui: { surface: "var(--surface)", line: "var(--border)", ink: "var(--ink)", muted: "var(--muted)", accent: "var(--band)", head: "var(--serif)", font: "var(--sans)", radius: "2px" },
  }));
})();

</script>
<!-- FILMKIT:END -->
</body></html>"""

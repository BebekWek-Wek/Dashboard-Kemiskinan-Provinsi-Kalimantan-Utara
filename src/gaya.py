"""Ornamen, kerapian kartu, dan animasi. Ornamen dibuat sendiri (bukan motif adat tertentu)."""
import base64
import streamlit as st

def _uri(svg): return "url(data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode() + ")"
_NS = "xmlns='http://www.w3.org/2000/svg'"
TEPI = _uri(f"<svg {_NS} width='14' height='42'><path d='M7 0l7 10.5-7 10.5-7-10.5z' fill='none' stroke='#f5a623' stroke-width='1.6'/><circle cx='7' cy='10.5' r='2.2' fill='#f5a623'/><path d='M7 24l5 7.5-5 7.5-5-7.5z' fill='#3d8bd4'/></svg>")
SULUR = _uri(f"<svg {_NS} width='220' height='220' fill='none' stroke='#8cc0ee' stroke-width='2'><path d='M110 110c0-34 26-60 58-60 26 0 42 18 42 38s-15 33-32 33-27-12-27-25 9-20 19-20'/><path d='M110 110c0 34-26 60-58 60-26 0-42-18-42-38s15-33 32-33 27 12 27 25-9 20-19 20'/><circle cx='110' cy='110' r='9'/></svg>")
OMBAK = _uri(f"<svg {_NS} width='120' height='22'><path d='M0 11q15-11 30 0t30 0 30 0 30 0' fill='none' stroke='#3d8bd4' stroke-width='2'/><path d='M0 18q15-11 30 0t30 0 30 0 30 0' fill='none' stroke='#f5a623' stroke-width='1.2'/></svg>")

CSS = f"""<style>
[data-testid=stSidebar]{{border-right:0}}
[data-testid=stSidebar]::after{{content:'';position:absolute;top:0;bottom:0;right:0;width:14px;background:{TEPI} repeat-y;animation:gulir 14s linear infinite;pointer-events:none}}
[data-testid=stSidebarContent]::before{{content:'';position:absolute;top:-40px;right:-90px;width:220px;height:220px;background:{SULUR};opacity:.16;animation:putar 60s linear infinite;pointer-events:none}}
.slogan-ombak{{height:22px;background:{OMBAK} repeat-x;animation:alir 7s linear infinite;margin:4px 0 12px}}
[data-testid=stPageLink] a{{transition:transform .2s,background .2s;border-left:3px solid transparent}}
[data-testid=stPageLink] a:hover{{transform:translateX(6px)}}
[data-testid=stPageLink] a[aria-current=page]{{border-left-color:#f5a623}}
/* kartu seragam dan setinggi baris */
.stat{{height:126px;box-sizing:border-box;overflow:hidden;margin-bottom:8px}}
.kpi{{height:126px}}
[data-testid=stHorizontalBlock]{{align-items:stretch}}
[data-testid=stColumn]>[data-testid=stVerticalBlock]{{height:100%}}
[data-testid=stColumn] [data-testid=stLayoutWrapper]:has(>[class*=st-key-pn]){{flex:1;display:flex;flex-direction:column}}
[class*=st-key-pn]{{flex:1;border-radius:16px!important;box-shadow:0 3px 14px #0b2a4a12;transition:box-shadow .25s,transform .25s}}
[class*=st-key-pn]:hover{{box-shadow:0 10px 26px #0b2a4a26;transform:translateY(-3px)}}
.stat,.info,.daerah,.card{{transition:transform .25s,box-shadow .25s}}
.stat:hover,.info:hover,.daerah:hover{{transform:translateY(-6px);box-shadow:0 12px 28px #0b2a4a2e}}
.info:hover .dot{{animation:goyang .6s}}
.daerah{{overflow:hidden}} .foto{{transition:transform .5s}} .daerah:hover .foto{{transform:scale(1.05)}}
/* animasi saat halaman dibuka */
.stat,.info,.daerah,.hero,[class*=st-key-pn]{{animation:muncul .7s ease both}}
[data-testid=stColumn]:nth-child(2) :is(.stat,.info,.daerah,[class*=st-key-pn]){{animation-delay:.12s}}
[data-testid=stColumn]:nth-child(3) :is(.stat,.info){{animation-delay:.24s}}
[data-testid=stColumn]:nth-child(4) :is(.stat,.info){{animation-delay:.36s}}
[data-testid=stColumn]:nth-child(5) .stat{{animation-delay:.48s}}
.hero{{background-size:auto 100%}}
@supports (animation-timeline:view()){{.daerah,[class*=st-key-pn]{{animation-timeline:view();animation-range:entry 0% entry 35%}}}}
.pembuka{{position:fixed;inset:0;z-index:999999;background:radial-gradient(circle at 50% 40%,#1565a8,#08203a 70%);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;animation:tutup .8s ease 2.2s forwards}}
.pembuka img{{width:min(360px,70vw);animation:muncul 1s ease both}}
.pembuka b{{font-size:1.5rem;margin-bottom:22px;text-align:center;animation:muncul .8s ease both}}
.pembuka i{{display:block;width:220px;height:4px;margin-top:26px;border-radius:4px;background:#f5a623;transform-origin:left;animation:isi 2.2s ease both}}
@keyframes muncul{{from{{opacity:0;translate:0 26px}}to{{opacity:1;translate:0 0}}}}
@keyframes tutup{{to{{opacity:0;visibility:hidden}}}}
@keyframes isi{{from{{transform:scaleX(0)}}}}
@keyframes gulir{{to{{background-position:0 420px}}}}
@keyframes alir{{to{{background-position:120px 0}}}}
@keyframes putar{{to{{transform:rotate(360deg)}}}}
@keyframes goyang{{30%{{transform:rotate(-12deg) scale(1.1)}}70%{{transform:rotate(10deg)}}}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}.pembuka{{display:none}}}}
</style>"""

def pasang(slogan_path):
    st.markdown(CSS, unsafe_allow_html=True)
    if not st.session_state.get("sudah_dibuka"):  # hanya sekali per sesi
        st.session_state.sudah_dibuka = True
        img = base64.b64encode(slogan_path.read_bytes()).decode()
        st.markdown(f"<div class='pembuka'><b>Poverty Intelligence Dashboard<br>Kalimantan Utara</b><img src='data:image/png;base64,{img}'><i></i></div>", unsafe_allow_html=True)

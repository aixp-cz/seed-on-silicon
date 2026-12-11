import re,subprocess,sys,os
os.environ['PATH']="D:/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin;D:/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib;"+os.environ['PATH']
S=sys.argv[1]
log=open(f'out/s{S}_f96.log').read()
cp=log.split("Critical path report for clock 'clkf'")[1].split("Critical path report for clock 'clk'")[0]
ms=re.findall(r'routing\s+[\d.]+\s+[\d.]+ Net \S+ \((\d+),(\d+)\) -> \((\d+),(\d+)\)\s+Info:\s+Sink \S+\.(\w+)\n',cp)
sx,sy=ms[0][:2]; lx,ly=ms[-1][2:4]; ex,ey=ms[-1][:2]
# last LUT before the final routing: tile of last "logic ... .O"
sub=lambda *a: subprocess.run(['icetime','-d','up5k','-P','sg48','-p','top.pcf',*a],capture_output=True,text=True).stdout
sub('-o',f'corner/s{S}.v',f'out/s{S}_f96.asc')
iv=open(f'corner/s{S}.v').read()
for i in range(8):
    mm=re.search(rf'\) lc40_{ex}_{ey}_{i} \((.*?)\);',iv,re.S)
    net=re.search(r'\.lcout\((net_\d+)\)',mm.group(1)).group(1)
    out=sub('-T',net,f'out/s{S}_f96.asc')
    tot=re.search(r'Total path delay: ([\d.]+)',out)
    ok=re.search(rf'lc40_{sx}_{sy}_\d+ \(LogicCell40\) \[clk\]',out)
    print(S,i,net,tot and tot.group(1),bool(ok))
    if ok: open(f'corner/ice_T_s{S}_{i}.txt','w').write(out)

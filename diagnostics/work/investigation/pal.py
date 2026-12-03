from __future__ import annotations
from pathlib import Path
from functools import cached_property
import argparse, struct, bisect, re, sys
from array import array
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE/'deps'))
import capstone as cs
mips = cs.Cs(cs.CS_ARCH_MIPS,cs.CS_MODE_MIPS64|cs.CS_MODE_LITTLE_ENDIAN)

def s16(v):
    return (v & 0xffff) - ((v & 0x8000) << 1)

class PalElf:
    def __init__(self):
        self.blob = (ROOT/'.work/castaway-disc/SLES_549.03').read_bytes()
        h = struct.unpack_from('<16sHHIIIIIHHHHHH',self.blob)
        _,size,count,name_index=h[6],h[11],h[12],h[13]
        headers = [struct.unpack_from('<10I',self.blob,h[6]+i*size) for i in range(count)]
        no,nl = headers[name_index][4:6]
        names = self.blob[no:no+nl]
        self.sections = {names[s[0]:names.index(0,s[0])].decode():(s[3],s[4],s[5]) for s in headers}
        self.start,self.offset,self.size=self.sections['.text']
        self.text=array('I',self.blob[self.offset:self.offset+self.size])
    def find_string(self,s):
        out=[]
        for name in ('.rodata','.data'):
            addr,off,size=self.sections[name]
            out.extend(addr+m.start() for m in re.finditer(re.escape(s.encode()+b'\0'),self.blob[off:off+size]))
        return out
    def data_refs(self,target):
        packed=struct.pack('<I',target)
        for n in ('.rodata','.data'):
            base,off,size=self.sections[n]
            for i in range(0,size-3,4):
                if self.blob[off+i:off+i+4]==packed: yield base+i
    @cached_property
    def lookup(self):
        refs={}
        for i,w in enumerate(self.text):
            if w>>26!=15: continue
            reg=(w>>16)&31; hi=(w&65535)<<16
            for j in range(i+1,min(i+20,len(self.text))):
                x=self.text[j]; op=x>>26; rs=x>>21&31; rt=x>>16&31
                if rs==reg and op in (0x08,0x09,0x0d,0x19,0x1e,0x1f,0x20,0x21,0x23,0x24,0x25,0x27,0x28,0x29,0x2b,0x31,0x37,0x39,0x3f):
                    va=hi+(x&65535 if op==0x0d else s16(x))
                    refs.setdefault(va,[]).append(self.start+j*4)
                if rt==reg and op in (8,9,10,11,12,13,14,15,24,25,26,27,30,32,33,35,36,37,39,55): break
                if op==2 or (op==0 and x&63==8): break
        return refs
    @cached_property
    def funcs(self):
        return sorted(set([self.start]+[((self.start+i*4+4)&0xf0000000)|((w&0x03ffffff)<<2) for i,w in enumerate(self.text) if w>>26==3]))
    def from_func(self,addr):
        return self.funcs[bisect.bisect_right(self.funcs,addr)-1]
    def disasm(self,a,b):
        for va in range(a,b,4):
            offset=self.offset+va-self.start
            raw=self.blob[offset:offset+4]
            w=int.from_bytes(raw,'little')
            decoded=next(mips.disasm(raw,va,1),None)
            label='>' if va in self.funcs else ' '
            print(f'{label} {va:08x} {w:08x} {decoded.mnemonic + " " + decoded.op_str if decoded else "?"}')

def arguments():
    p=argparse.ArgumentParser(); p.add_argument('--refs',nargs='+');p.add_argument('--addr',nargs='+');p.add_argument('--dis',nargs=2);return p.parse_args()

if __name__=='__main__':
    p=arguments();e=PalElf()
    if p.dis:e.disasm(*[int(v,16) for v in p.dis]);exit()
    pairs=[(s,e.find_string(s)) for s in p.refs or []]+[(arg,[int(arg,16)]) for arg in p.addr or []]
    for key,addresses in pairs:
        print(f'{key}:')
        for va in addresses:
            print(f'  {va:08x} code: '+', '.join(f'{a:08x} (fn {e.from_func(a):08x})' for a in e.lookup.get(va,[])))
            print(f'           data: '+', '.join(f'{r:08x}' for r in e.data_refs(va)))

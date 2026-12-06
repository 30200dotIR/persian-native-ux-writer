"""Conservative ICU MessageFormat 1 structural inspection for JSON/ARB strings.

Not a replacement for the application's ICU parser. Unknown simple braces are
reported as unsupported rather than being interpreted as valid ICU messages.
"""
from __future__ import annotations
import re
from collections import Counter

NAME = re.compile(r'[A-Za-z_][\w.\-]*')
SELECTOR = re.compile(r'=?-?\d+(?:\.\d+)?|[\w.-]+')
OFFSET = re.compile(r'offset\s*:\s*(\d+)')
COMPLEX = {'plural','selectordinal','select'}

class ParseError(ValueError):
    """An unsupported or malformed ICU structure."""

class Parser:
    def __init__(self, text):
        self.text = text
        self.i = 0
        self.n = len(text)

    def space(self):
        while self.i < self.n and self.text[self.i].isspace(): self.i += 1

    def take(self, ch):
        self.space()
        if self.i >= self.n or self.text[self.i] != ch: raise ParseError(f'expected {ch!r} at {self.i}')
        self.i += 1

    def token(self, pattern):
        self.space(); m = pattern.match(self.text, self.i)
        if not m: raise ParseError(f'expected token at {self.i}')
        self.i = m.end(); return m.group()

    def quote(self, plural=False):
        # ICU apostrophe-friendly quoting: apostrophe starts quoting only before syntax.
        t=self.text; self.i+=1
        if self.i<self.n and t[self.i]=="'": self.i+=1; return
        if self.i>=self.n or t[self.i] not in ('{}#' if plural else '{}'): return
        while self.i<self.n:
            if t[self.i]=="'":
                self.i+=1
                if self.i<self.n and t[self.i]=="'": self.i+=1;continue
                return
            self.i+=1

    def message(self, nested=False, plural=False, depth=0):
        if depth>64: raise ParseError('nesting exceeds 64 levels')
        nodes=[]; hashes=0
        while self.i<self.n:
            ch=self.text[self.i]
            if ch=="'": self.quote(plural);continue
            if ch=='}':
                if not nested: raise ParseError(f'unmatched closing brace at {self.i}')
                self.i+=1;return nodes,hashes
            if ch=='{':
                nodes.append(self.argument(depth+1,plural));continue
            if ch=='#' and plural: hashes+=1
            self.i+=1
        if nested: raise ParseError('unclosed branch')
        return nodes,hashes

    def argument(self, depth, plural):
        self.take('{'); name=self.token(NAME); self.space()
        if self.i<self.n and self.text[self.i]=='}':
            self.i+=1;return (name,'simple','',0,{})
        self.take(','); kind=self.token(NAME);self.space()
        if kind not in COMPLEX:
            style=''
            if self.i<self.n and self.text[self.i]==',':
                self.i+=1;start=self.i
                while self.i<self.n and self.text[self.i]!='}':
                    if self.text[self.i]=='{': raise ParseError('unsupported nested formatter')
                    self.i+=1
                style=self.text[start:self.i].strip()
            self.take('}');return (name,kind,style,0,{})
        self.take(',');self.space();offset=0; branches={}
        m=OFFSET.match(self.text,self.i)
        if m and kind!='select': offset=int(m.group(1));self.i=m.end()
        while True:
            self.space()
            if self.i>=self.n: raise ParseError('unclosed argument')
            if self.text[self.i]=='}': self.i+=1;break
            key=self.token(SELECTOR)
            if key in branches: raise ParseError(f'duplicate selector {key}')
            self.take('{');branches[key]=self.message(True,kind!='select' or plural,depth)
        if 'other' not in branches: raise ParseError(f'{name} {kind} missing other')
        return (name,kind,'',offset,branches)

def parse(text):
    """Return structural nodes and unquoted plural-number references."""
    return Parser(text).message()

def arguments(nodes):
    """Collect actual argument identifiers and types, not branch text."""
    out=set()
    for name,kind,style,offset,branches in nodes:
        out.add((name,kind))
        for children,_ in branches.values(): out.update(arguments(children))
    return out

def compare_messages(left,right,path=()):
    """Compare branch contracts while allowing locale-specific plural categories."""
    issues=[]
    def add(kind,**detail): issues.append({'kind':kind,'icu_path':list(path),**detail})
    a,ha=left;b,hb=right
    ka=Counter((x[0],x[1],x[2],x[3]) for x in a if x[1]!='simple');kb=Counter((x[0],x[1],x[2],x[3]) for x in b if x[1]!='simple')
    if ka!=kb: add('icu_argument_structure',source=[list(x) for x in ka.elements()],target=[list(x) for x in kb.elements()])
    sa={x[0] for x in a if x[1]=='simple'};sb={x[0] for x in b if x[1]=='simple'}
    if sa!=sb: add('icu_branch_placeholders',source=sorted(sa),target=sorted(sb))
    if bool(ha)!=bool(hb): add('icu_branch_number_reference',source=ha,target=hb)
    ag={};bg={}
    for node in a:
        if node[4]: ag.setdefault((node[0],node[1]),[]).append(node)
    for node in b:
        if node[4]: bg.setdefault((node[0],node[1]),[]).append(node)
    for k in sorted(ag.keys() & bg.keys()):
        if len(ag[k])!=1 or len(bg[k])!=1:
            add('icu_repeated_complex_manual_review',argument=k[0]);continue
        aa,bb=ag[k][0][4],bg[k][0][4]
        required=set(aa) if k[1]=='select' else {s for s in aa if s.startswith('=')}|{'other'}
        target_explicit=set(bb) if k[1]=='select' else {s for s in bb if s.startswith('=')}|{'other'}
        if required!=target_explicit: add('icu_selectors_changed',argument=k[0],source=sorted(required),target=sorted(target_explicit))
        for selector in sorted(set(aa)&set(bb)):
            issues.extend(compare_messages(aa[selector],bb[selector],path+(k[0],selector)))
        # New locale-specific plural branches can differ grammatically. Compare
        # against other as a review candidate, not an exact-language requirement.
        if k[1]!='select':
            for selector in sorted(set(bb)-set(aa)):
                if not selector.startswith('=') and 'other' in aa:
                    issues.extend(compare_messages(aa['other'],bb[selector],path+(k[0],selector)))
    return issues

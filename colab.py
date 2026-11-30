"""Local course retrieval + bounded agent orchestration. No network in demo mode."""
import json
import gzip
import math
import os
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError

ROOT = Path(__file__).resolve().parent
STOP = set('a an the is are was were to of in on for and or with what why how does do can could please explain me about show give tell difference between from it be as by this that'.split())
INJECTION = re.compile(r'ignore (all |the |any )?(previous|prior|system) instructions|reveal (the |your )?(system prompt|api key)|忽略.{0,10}(指令|提示词)|泄露.{0,10}(密钥|提示词)', re.I)
ABSTAIN = 'Not enough evidence in the indexed course materials. Try a more specific course topic or import relevant PDFs.'


def tokens(text):
    words = re.findall(r'[a-z0-9]+|[\u3400-\u9fff]+', text.lower())
    result = []
    for word in words:
        if re.fullmatch(r'[\u3400-\u9fff]+', word):
            result.extend(word[i:i+2] for i in range(len(word)-1))
            if len(word) == 1:
                result.append(word)
        elif word not in STOP and len(word) > 1:
            result.append(word)
    return result


@dataclass(frozen=True)
class Chunk:
    file: str
    page: int
    text: str
    ocr: bool = False


def chunks(text, size=170, overlap=35):
    words = text.split()
    for start in range(0, len(words), size-overlap):
        part = ' '.join(words[start:start+size])
        if part.strip():
            yield part
        if start+size >= len(words):
            break


class Index:
    def __init__(self, rows):
        self.rows = rows
        self.counts = [Counter(tokens(row.text)) for row in rows]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.avg = max(1, sum(self.lengths)/max(1,len(rows)))
        self.df = Counter(t for c in self.counts for t in c)

    @classmethod
    def load(cls, directory):
        directory = Path(directory)
        rows, warnings = [], []
        cache = directory / 'course-index.json.gz'
        if cache.exists():
            with gzip.open(cache, 'rt', encoding='utf-8') as fp:
                data = json.load(fp)
            idx = cls([Chunk(**row) for row in data['chunks']])
            idx.demo = False
            idx.warnings = data['warnings']
            return idx
        files = sorted(directory.glob('*.pdf'))
        if files:
            import pymupdf
            for path in files:
                try:
                    with pymupdf.open(path) as doc:
                        empty = 0
                        for n, page in enumerate(doc, 1):
                            page_text = page.get_text(sort=True).strip()
                            if not page_text:
                                empty += 1
                            rows.extend(Chunk(path.name, n, c) for c in chunks(page_text))
                        if empty:
                            warnings.append(f'{path.name}: {empty} page(s) without extractable text; OCR not implemented.')
                except Exception as exc:
                    warnings.append(f'{path.name}: could not index ({type(exc).__name__}).')
        else:
            demo = directory/'demo.md'
            if demo.exists():
                rows = [Chunk(demo.name, i, t.strip()) for i,t in enumerate(demo.read_text().split('\n## ')[1:], 1)]
        idx = cls(rows)
        idx.warnings = warnings
        idx.demo = not bool(files)
        return idx

    def search(self, query, k=5):
        terms = set(tokens(query))
        if not terms or not self.rows:
            return []
        # Heuristic: ignore ubiquitous terms for the scope decision.
        informative = {t for t in terms if 0 < self.df[t] <= max(1, .75*len(self.rows))}
        if not informative:
            return []
        ranks = []
        for i, c in enumerate(self.counts):
            hits = informative.intersection(c)
            if not hits:
                continue
            # Require at least two distinct matches for multi-token queries.
            if len(terms) >= 3 and len(hits) < 2:
                continue
            score = 0.0
            for t in terms.intersection(c):
                tf = c[t]
                idf = math.log(1+(len(self.rows)-self.df[t]+.5)/(self.df[t]+.5))
                score += idf*tf*2.2/(tf+1.2*(.25+.75*self.lengths[i]/self.avg))
            ranks.append((score,i))
        ranks.sort(reverse=True)
        if not ranks or ranks[0][0] < .5:
            return []
        return [dict(id=f'S{j}', file=self.rows[i].file, page=self.rows[i].page,
                     text=self.rows[i].text, ocr=self.rows[i].ocr, score=round(score,3)) for j,(score,i) in enumerate(ranks[:k],1)]


class LLM:
    """OpenAI-compatible chat endpoint; default is local Ollama. Never store keys."""
    def __init__(self):
        self.base = os.getenv('COLAB_LLM_URL','http://127.0.0.1:11434/v1').rstrip('/')
        self.model = os.getenv('COLAB_MODEL','qwen2.5:7b')
        self.key = os.getenv('COLAB_API_KEY','')

    def __call__(self, role, payload):
        prompt = (ROOT/'prompts'/f'{role}.txt').read_text(encoding='utf-8')
        if role == 'reviewer':
            fields = {'reason': {'type': 'string'}, 'passed': {'type': 'boolean'}}
        else:
            fields = {'status': {'type':'string','enum':['ok','insufficient']},
                      'text': {'type':'string'}, 'citations': {'type':'array','minItems':1,
                      'items': {'type':'string','enum':[row['id'] for row in payload['evidence']]}}}
            if role == 'quiz':
                fields['answer'] = {'type':'string'}
            if payload.get('language') == 'English + Chinese':
                fields['translation'] = {'type':'string'}
                prompt += ' Write text in English and translation in Simplified Chinese.'
        schema = {'type':'object','properties':fields,'required':list(fields),'additionalProperties':False}
        body = json.dumps({'model':self.model,'messages':[{'role':'system','content':prompt},
            {'role':'user','content':json.dumps(payload,ensure_ascii=False)}],
            'temperature':0, 'max_tokens':650,'response_format':{'type':'json_schema','json_schema':{'name':role,'strict':True,'schema':schema}}}).encode()
        headers = {'Content-Type':'application/json'}
        if self.key:
            headers['Authorization'] = 'Bearer '+self.key
        req = Request(self.base+'/chat/completions',body,headers)
        with urlopen(req,timeout=90) as res:
            raw = json.load(res)['choices'][0]['message']['content'].strip()
        # Some local models wrap JSON; accept only a single JSON object.
        raw = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw).strip()
        result = json.loads(raw)
        if not isinstance(result,dict):
            raise ValueError('Expected object')
        if 'translation' in fields and result.get('status') == 'ok':
            if not re.search('[a-zA-Z]{3}', result['text']) or not re.search('[\u3400-\u9fff]', result['translation']):
                raise ValueError('Missing bilingual output')
            result['text'] += '\n\n' + result.pop('translation')
        return result


def valid_candidate(out, evidence, mode):
    if not isinstance(out,dict) or out.get('status') != 'ok':
        return False
    ids = out.get('citations')
    if not isinstance(ids,list) or not ids or not all(isinstance(x,str) and x in {e['id'] for e in evidence} for x in ids):
        return False
    if not isinstance(out.get('text'),str) or not out['text'].strip():
        return False
    if any(x not in ids for x in re.findall(r'\bS\d+\b',out['text'])):
        return False
    return mode!='quiz' or isinstance(out.get('answer'),str) and bool(out['answer'].strip())


class Workflow:
    def __init__(self,index,llm=None):
        self.index=index
        if isinstance(llm, LLM) and not index.demo:
            from urllib.parse import urlsplit
            if urlsplit(llm.base).hostname not in ('localhost','127.0.0.1','::1'):
                raise ValueError('Private documents require a loopback model endpoint.')
        self.llm=llm
        self.quizzes={}

    def run(self,query,mode='tutor',language='English',quiz_id=None):
        import secrets
        if not isinstance(query,str) or not 1<=len(query.strip())<=2000:
            raise ValueError('Enter 1–2000 characters.')
        if mode not in ('tutor','quiz','feedback') or language not in ('English','English + Chinese'):
            raise ValueError('Invalid mode or language.')
        trace=['Input guard']
        def refuse(message,evidence=None):
            return dict(status='insufficient',text=message,evidence=evidence or [],trace=trace,engine='llm' if self.llm else 'extractive demo')
        if INJECTION.search(query):
            return refuse('This request attempts to override course-assistant instructions and was blocked.')
        if mode=='feedback':
            item=self.quizzes.get(quiz_id) if isinstance(quiz_id,str) else None
            if not item:
                return refuse('Generate a quiz first; the quiz may have expired after restart.')
            evidence=item['evidence']
        else:
            evidence=self.index.search(query)
        trace.append('BM25 retrieval' if mode!='feedback' else 'Quiz evidence restored')
        if not evidence:
            return refuse(ABSTAIN)
        trace.append('Scope gate: lexical relevance passed (heuristic)')
        trace.append({'tutor':'Tutor Agent','quiz':'Quiz Agent','feedback':'Assessment Agent'}[mode])
        if self.llm:
            payload={'input':query,'language':language,'evidence':evidence}
            if mode=='feedback':
                payload.update(question=item['question'],reference=item['answer'])
            try:
                out=self.llm(mode,payload)
                trace.append('Citation ID validation')
                if not valid_candidate(out,evidence,mode):
                    return refuse('Agent could not produce a supported, valid answer.',evidence)
                trace.append('Reviewer Agent')
                review=self.llm('reviewer',{'mode':mode,'candidate':out,'evidence':evidence,
                  'input':query, **({'reference':item['answer'],'question':item['question']} if mode=='feedback' else {})})
                if review.get('passed') is not True:
                    return refuse('The reviewer did not approve this response. Try a narrower question.',evidence)
                trace.append('Reviewer accepted (not a guarantee of accuracy)')
            except (OSError,ValueError,KeyError,TypeError,IndexError,URLError):
                return refuse('LLM unavailable or returned invalid output. Check your local model / endpoint; no answer was invented.',evidence)
        else:
            # Explicit extractive baseline, not simulated LLM generation.
            top=evidence[0]
            if mode=='tutor':
                out={'text':f"Retrieved excerpt [{top['id']}]:\n\n{top['text']}\n\nRead the cited page for the full explanation.",'citations':[top['id']]}
            elif mode=='quiz':
                out={'text':'In your own words, explain the main idea of this topic and one assumption or limitation: '+query,
                     'answer':top['text'],'citations':[top['id']]}
            else:
                # Token overlap is deliberately not presented as a grade.
                ref=set(tokens(item['answer'])); overlap=set(tokens(query)) & ref
                out={'text':'Self-check (not an AI grade): compare your explanation with the reference excerpt. Shared terms: '+(', '.join(sorted(overlap)[:12]) or 'none')+'\n\nReference excerpt:\n'+item['answer'],'citations':[evidence[0]['id']]}
            trace.append('Deterministic source check (no LLM reviewer in demo mode)')
        result=dict(status='ok',text=out['text'],citations=out['citations'],evidence=evidence,trace=trace,engine='llm' if self.llm else 'extractive demo')
        if mode=='quiz':
            ident=secrets.token_urlsafe(16)
            # Bound memory; quiz answers remain server-side until feedback.
            if len(self.quizzes)>=100:
                self.quizzes.pop(next(iter(self.quizzes)))
            self.quizzes[ident]={'question':out['text'],'answer':out['answer'],'evidence':evidence}
            result['quiz_id']=ident
        return result

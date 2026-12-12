#!/usr/bin/env python3
"""중급 자료 한 벌(sets.json, data.js)을 교재 원고(55)와 카드 원고(52)에서 뽑는다.
쓰는 법: python3 build_data.py <55 원고.md> <52 카드.md> <내보낼 폴더>
문장은 원고에서 그대로 가져오고, 고쳐 쓰지 않는다."""
import json, re, sys, os

BOOK, CARD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
B = open(BOOK, encoding='utf-8').read()
C = open(CARD, encoding='utf-8').read()


def block(text, head, stop=r'\n#{1,3} '):
    """head 줄 바로 아래부터 다음 제목 전까지."""
    i = text.find(head)
    if i < 0:
        raise KeyError(head)
    i = text.find('\n', i) + 1
    m = re.search(stop, text[i:])
    return text[i:i + m.start()].strip() if m else text[i:].strip()


def chapter(n):
    i = B.find(f'\n## {n}장 ')
    j = B.find('\n## ', i + 5)
    k = B.find('\n# ', i + 5)
    end = min(x for x in (j, k) if x > 0)
    return B[i:end]


def sub(ch, pattern):
    m = re.search(r'^### ' + pattern + r'[^\n]*$', ch, flags=re.M)
    if not m:
        return None, None
    title = m.group(0)[4:]
    body = ch[m.end():]
    nx = re.search(r'\n### ', body)
    return title, (body[:nx.start()] if nx else body).strip()


def table_rows(md):
    rows = [l for l in md.splitlines() if l.startswith('|')]
    out = []
    for r in rows[2:]:
        out.append([c.strip() for c in r.strip('|').split('|')])
    return out


def card_table(section_head):
    sec = block(C, section_head)
    return {r[0]: r for r in table_rows(sec) if r and re.match(r'^[가-힣]+-', r[0])}, sec


def quote_lines(sec):
    return [l[1:].strip() for l in sec.splitlines() if l.startswith('>')]

# ---------- 레벨 ----------
CODES = {1: '1-2', 2: '1-2-3', 3: '1-2-2', 4: '1-2-3-2-3', 5: '1-2-3-3-2-3-3', 6: '1-2-3-1', 7: '1-2-2-1', 8: '3-2-1-2'}
CELLS = {6: ['1 주장', '2 근거', '3 증명', '1 다시 주장'], 7: ['1 행동', '2 이유', '2 방법', '1 다시 행동'], 8: ['3 문제 상황', '2 손실', '1 아이디어', '2 이익']}
ALIAS = {6: '프렙', 7: '아하', 8: '크립'}
STORY = {1: 'study', 2: 'study', 3: 'study', 4: 'study', 5: 'study', 6: 'survey', 7: 'interview', 8: 'calendar', 9: 'sign'}
D5 = {9: '꿈', 10: '트렌드', 11: '어려움', 12: '가치관', 'F': '다름'}
SELF = {
    1: ['1이 한 문장으로 있습니까?', '2가 "왜?"에 답합니까?'],
    2: ['3이 언제, 어디서, 누가, 몇이나를 담았습니까?', '듣는 사람이 다시 세어 볼 수 있는 3입니까?'],
    3: ['2가 두 개이고, 둘이 서로 다른 말입니까?', '둘째 근거가 반론을 받아 냅니까?'],
    4: ['2마다 바로 뒤에 3이 있습니까?', '각 3이 바로 앞의 2를 받칩니까?'],
    5: ['근거마다 증명이 둘입니까?', '가진 3이 받치는 만큼만 주장했습니까?'],
    6: ['1 주장, 2 근거, 3 증명, 1 다시 주장이 모두 있습니까?', '1 다시 주장이 같은 뜻, 다른 표현입니까?', '1 다시 주장에 새 사실이나 할 일이 섞이지 않았습니까?'],
    7: ['1이 듣는 사람이 할 일입니까?', '이유와 방법이 둘 다 있습니까?', '1 다시 행동에 언제, 무엇부터가 있습니까?'],
    8: ['3으로 열었고, "그런데"가 있습니까?', '손실이 듣는 사람의 손실이고, 부풀리지 않았습니까?', '아이디어가 그 손실을 막고, 이익이 있습니까?'],
    9: ['질문에 맞는 말을 골랐습니까?', '네 칸이 모두 있습니까?', '30초 안에 말했습니까?'],
    10: ['3이 내가 직접 겪고 센 것입니까?', '경험카드의 센 것 칸이 채워져 있습니까?'],
    11: ['맞는 균형체크 쌍 하나로 살폈습니까?', '비어 있던 쪽을 채워 다시 말했습니까?'],
    12: ['꼬리질문이 어느 칸을 묻는지 먼저 말했습니까?', '모르는 것은 솔직하게 말하고 알아볼 방법을 붙였습니까?'],
    'F': ['다섯 답마다 3이 있었습니까?', '마지막 문장이 다시 주장이었습니까?'],
}

lvcard = {}
for r in table_rows(block(C, '### 2-2. 레벨 카드')):
    if r[0].isdigit():
        lvcard[int(r[0])] = {'new': r[3], 'play': r[4]}
for r in table_rows(block(C, '### 3-1. 레벨 카드')):
    if r[0].isdigit():
        lvcard[int(r[0])] = {'new': r[2], 'play': r[3]}

part_parent = {}
for name, (a, b) in {'1부': ('# 1부 ', '# 2부 '), '2부': ('# 2부 ', '# 3부 '), '3부': ('# 3부 ', '# 마지막 도전')}.items():
    seg = B[B.find(a):B.find(b)]
    m = re.search(r'### 선생님과 보호자께\n(.*?)(?=\n#{1,3} |\Z)', seg, flags=re.S)
    part_parent[name] = m.group(1).strip() if m else ''

levels = []
for n in range(1, 13):
    ch = chapter(n)
    head = ch.strip().splitlines()[0][3:]
    title_full = re.sub(r'^\d+장 ', '', head)
    title, subtitle = [x.strip() for x in title_full.split(' · ', 1)]
    _, scene = sub(ch, '장면')
    rt, read = sub(ch, '읽기')
    _, askb = sub(ch, '삼장법사의 질문')
    ask = [re.sub(r'^\*\*[^*]+질문\.\*\*\s*', '', l).strip() for l in askb.splitlines() if re.match(r'^\*\*[^*]+질문\.\*\*', l)]
    ct, chal = sub(ch, r'도전(?! 둘째)')
    close_t, close = None, None
    for pat in ('장을 마치며', '[가-힣]+, 이름을 받다', '1부를 마치며'):
        t, b = sub(ch, pat)
        if b:
            close_t, close = t, b
            break
    if not close:
        close_t, close = f'{n}장을 마쳤습니다', ''
    if n == 5:
        close_t = '1부를 마치며'
    if close_t == '장을 마치며':
        close_t = f'{n}장을 마쳤습니다'
    part = '1부' if n <= 5 else ('2부' if n <= 8 else '3부')
    L = {'l': n, 'stage': 1 if n <= 5 else (2 if n <= 8 else 3), 'code': CODES.get(n), 'new': lvcard[n]['new'] if n in lvcard else '',
         'story': STORY.get(n), 'title': title, 'subtitle': subtitle, 'self': SELF[n],
         'book': {'scene': scene, 'readTitle': rt.replace('읽기 · ', ''), 'read': read, 'ask': ask,
                  'close': close, 'closeTitle': close_t, 'parent': part_parent[part],
                  'challenge': {'title': (ct or '도전').replace('도전 · ', '') if ct and ct != '도전' else '도전', 'body': chal or ''}}}
    if n in CELLS:
        L['cells'] = CELLS[n]
        L['alias'] = ALIAS[n]
    if n in D5:
        L['d5'] = D5[n]
    if n in lvcard:
        L['play'] = [x.strip() for x in lvcard[n]['play'].split(' / ')]
    levels.append(L)

# 마지막 도전
F = B[B.find('# 마지막 도전'):B.find('\n# 부록')]
fscene = block(F, '## 장면')
mock_rows = table_rows(block(F, '## 다섯 질문 모의 면접 한 쪽'))
levels.append({'l': 'F', 'stage': 3, 'code': None, 'new': '다섯 질문 모의 면접', 'story': None, 'title': '다름', 'subtitle': '다섯 질문 모의 면접',
               'self': SELF['F'], 'd5': '다름',
               'book': {'scene': fscene, 'readTitle': '하는 차례', 'read': block(F, '## 하는 차례'), 'ask': [],
                        'close': block(F, '## 이 책을 마치며', r'\n---'), 'closeTitle': '이 책을 마치며', 'parent': part_parent['3부'],
                        'challenge': {'title': '', 'body': ''}},
               'mock': [{'turn': r[0], 'd5': r[1], 'q': r[2]} for r in mock_rows]})

# ---------- 세트 ----------
sets = []

def sentence_set(sid, name, deck, lv, head, src='book'):
    rows, sec = card_table(head)
    front = sec.split('질문 카드 앞면', 1)[1] if '질문 카드 앞면' in sec else sec
    front = re.split(r'질문 카드 뒷면|뒷면:|\n\|', front)[0]
    qs = [q for q in quote_lines(front) if not q.startswith('[')]
    cards, traps = {}, {}
    for k, r in rows.items():
        key = k.split('-', 1)[1]
        text, back = r[1], r[2]
        if key.startswith('X'):
            traps[key] = {'text': text, 'src': src, 'reason': back.replace('함정 · ', '')}
            continue
        c = {'text': text, 'src': src}
        m = re.match(r'^(\d)(?: ([●▲]))?', back)
        if m and re.match(r'^\d[a-d]?r?$', key):
            c['no'] = int(m.group(1))
            if m.group(2):
                c['pair'] = m.group(2)
            if key.endswith('r'):
                c['again'] = True
        else:
            mm = re.match(r'^(\d{4})-(.+)$', key)
            code = '-'.join(mm.group(1)) if mm else None
            cell = mm.group(2) if mm else key
            c['cell'] = cell
            c['code'] = code
            idx = {'1-2-3-1': ['주장', '근거', '증명', '다시 주장'], '1-2-2-1': ['행동', '이유', '방법', '다시 행동'], '3-2-1-2': ['문제 상황', '손실', '아이디어', '이익']}[code].index(cell)
            c['no'] = int(code.split('-')[idx])
        cards[key] = c
    s = {'id': sid, 'name': name, 'deck': deck, 'levels': lv, 'reading': [q for q in qs[:-1]], 'question': qs[-1] if qs else '', 'cards': cards, 'traps': traps}
    lay = {}
    for l in quote_lines(sec):
        m = re.match(r'^레벨 (\d) · [\d-]+ · (.+)$', l)
        if m:
            lay[m.group(1)] = [x.strip() for x in m.group(2).split(',')]
    if lay:
        s['layouts'] = lay
    sets.append(s)
    return s

sentence_set('study', '자습실', 1, [1, 2, 3, 4, 5], '### 2-4. 자습실 세트')
cam = sentence_set('camellia', '동백꽃', 1, [1, 2, 3, 4, 5], '### 2-5. 동백꽃 세트', src='card')
cam['note'] = '책에 없는 카드 전용 이야기. 원문을 옮기지 않고 장면만 풀어 씀. 원문 대조와 국어 교사 감수 전.'
sentence_set('survey', '설문', 2, [6], '### 3-2. 설문 세트')
sentence_set('interview', '인터뷰', 2, [7], '### 3-3. 인터뷰 세트')
sentence_set('calendar', '달력', 2, [8], '### 3-4. 달력 세트')
sign = sentence_set('sign', '표지', 2, [9], '### 3-5. 표지 세트')
sq = quote_lines(block(C, '### 3-5. 표지 세트'))
sign['reading'] = [sq[0]]
sign['question'] = ''
sign['people'] = [{'text': sq[1], 'code': '1-2-3-1'}, {'text': sq[2], 'code': '1-2-2-1'}, {'text': sq[3], 'code': '3-2-1-2'}]

# ---------- 5D 질문 덱 ----------
d5cards = [{'en': r[0].split(' · ')[0], 'ko': r[0].split(' · ')[1], 'asks': r[1], 'expCell': r[2]} for r in table_rows(block(C, '### 4-1. 5D 카드'))]
trap = {r[0]: {'answer': r[1], 'why': r[2]} for r in table_rows(block(C, '### 4-3. 함정 답 40장'))}
qsec = block(C, '### 4-2. 질문 카드 40장', r'\n### ')
questions = []
for r in table_rows(qsec):
    if re.match(r'^(꿈|트렌드|어려움|가치관|다름)-\d$', r[0]):
        questions.append({'id': r[0], 'd5': r[0].split('-')[0], 'q': r[1], 'three': r[2], 'code': r[3], 'trap': trap[r[0]]})
assert len(questions) == 40 and all('trap' in q for q in questions)

# ---------- 꼬리질문, 균형체크 ----------
fsec = C[C.find('꼬리질문 카드 다섯 장'):C.find('## 4. 5D 질문 덱')]
followups = [{'q': r[0], 'asks': r[1], 'how': r[2]} for r in table_rows(fsec)]
checks = [
    {'name': '사실과 생각', 'alias': '프렙', 'sides': [{'name': '생각', 'cells': '1 주장, 2 근거', 'say': '내 생각'}, {'name': '사실', 'cells': '3 증명', 'say': '내가 보고 센 것'}]},
    {'name': '이해와 행동', 'alias': '아하', 'sides': [{'name': '이해', 'cells': '2 이유, 2 방법', 'say': '왜 하는지, 어떻게 하는지 알게 하는 말'}, {'name': '행동', 'cells': '1 행동, 1 다시 행동', 'say': '듣는 사람이 할 일'}]},
    {'name': '손실과 이익', 'alias': '크립', 'sides': [{'name': '손실', 'cells': '2 손실', 'say': '안 하면 잃는 것'}, {'name': '이익', 'cells': '2 이익', 'say': '하면 얻는 것'}]},
]

# ---------- 연습 문제(책의 해 보기·도전 둘째와 풀이에서) ----------
def items(pairs):
    return [{'t': t, 'ans': a if isinstance(a, list) else [a], 'why': w} for t, a, w in pairs]

exercises = {
    '1': [{'kind': 'choose', 'title': '도전 둘째 · 세어서 확인할 수 있는 주장', 'opts': ['○', '✕'], 'ask': '세어서 확인할 수 있는 주장이면 ○, 아니면 ✕를 고르세요.',
           'items': items([('ㄱ. 급식실 줄이 너무 길다.', '✕', '"너무 길다"는 느낌입니다.'), ('ㄴ. 비 오는 날에는 지각하는 학생이 맑은 날보다 많다.', '○', ''),
                           ('ㄷ. 우리 학교 학생들은 책을 싫어한다.', '✕', '"싫어한다"는 확인할 수 없습니다.'), ('ㄹ. 체육 시간 다음 교시에는 엎드려 있는 학생이 다른 교시보다 많다.', '○', ''),
                           ('ㅁ. 학교 와이파이는 최악이다.', '✕', '"최악"은 느낌입니다.')])}],
    '2': [{'kind': 'choose', 'title': '견주어 보기 · 생각일까, 확인할 수 있는 것일까', 'opts': ['내 생각', '확인할 수 있는 것'], 'ask': '중간 발표에서 나온 말입니다. 내 생각인지, 누구나 확인할 수 있는 것인지 고르세요.',
           'items': items([('자습실에 가 보면 가방만 있는 자리가 정말 많아요. 누구나 알 거예요.', '내 생각', '"정말 많다", "누구나 알 것"은 생각입니다.'),
                           ('첫째 주 화요일 저녁 7시 정각에 두 명이 함께 세어 보니, 60석 가운데 가방만 놓인 자리가 14석이었어요.', '확인할 수 있는 것', '언제, 어디서, 누가, 몇이나를 모두 담았습니다.')])}],
    '3': [{'kind': 'choose', 'title': '도전 둘째 · 반대 사례 찾기', 'opts': ['반대 사례', '반대 사례 아님'], 'ask': '"사람이 많이 온 날 학생들이 돌아간다"를 뒤집는 날을 고르세요. 온 학생이 55명 이상인 날입니다.',
           'items': items([('첫째 주 화요일 · 온 학생 55 · 가방 14 · 돌아간 학생 9', '반대 사례 아님', ''), ('첫째 주 목요일 · 온 학생 55 · 가방 4 · 돌아간 학생 0', '반대 사례', '55명이 와도 아무도 돌아가지 않았습니다.'),
                           ('둘째 주 목요일 · 온 학생 56 · 가방 11 · 돌아간 학생 7', '반대 사례 아님', '')])}],
    '4': [{'kind': 'count', 'title': '도전 둘째 · 열흘 모두 셈하기', 'ask': '앉을 수 있는 자리는 60 − 가방만 놓인 자리입니다. 셈해 적어 보세요.',
           'rows': ['첫째 주 화요일 · 가방 14 · 앉을 수 있는 자리', '첫째 주 수요일 · 가방 12 · 앉을 수 있는 자리', '둘째 주 수요일 · 가방 15 · 앉을 수 있는 자리', '둘째 주 목요일 · 가방 11 · 앉을 수 있는 자리'],
           'ans': [46, 48, 45, 49]}],
    '5': [{'kind': 'choose', 'title': '해 보기 · 함정 찾기', 'opts': ['느낌', '확인하지 않은 근거', '짐작', '1을 받치지 않음'], 'ask': '네 문장은 민재네 주장을 받치지 못합니다. 왜 함정인지 고르세요.',
           'items': items([('ㄱ. 자습실은 조용해서 공부가 잘됩니다.', '느낌', ''), ('ㄴ. 요즘 학생들은 공부를 더 많이 하기 때문입니다.', '확인하지 않은 근거', ''),
                           ('ㄷ. 아마 다른 학교 자습실도 비슷할 것 같습니다.', '짐작', ''), ('ㄹ. 우리 학교 자습실은 도서관 옆 2층에 있습니다.', '1을 받치지 않음', '맞는 말이지만 1을 받치지 않습니다.')])}],
    '6': [{'kind': 'choose', 'title': '해 보기 · 닫는 말이 아닌 것', 'opts': ['○', '✕'], 'ask': '1 주장이 "설문 결과를 말할 때는 누가 답했는지를 함께 밝혀야 합니다."일 때, 1 다시 주장으로 알맞으면 ○, 아니면 ✕를 고르세요.',
           'items': items([('몇 퍼센트인지보다 누구에게 물었는지가 결과의 얼굴을 정합니다.', '○', ''), ('그러니 다음 설문부터는 종이로 받읍시다.', '✕', '할 일을 붙였습니다.'),
                           ('게다가 단톡방 설문은 한 사람이 두 번 답할 수도 있었습니다.', '✕', '새 사실입니다.')])}],
    '7': [{'kind': 'choose', 'title': '도전 둘째 · 세 줄 기록 가려 적기', 'opts': ['첫째 줄', '둘째 줄', '셋째 줄', '넣지 않음'], 'ask': '첫째 줄은 들은 말 그대로, 둘째 줄은 예상과 달랐던 점, 셋째 줄은 더 알아볼 것입니다.',
           'items': items([('ㄱ. "검사 전에 환자에게 무엇을 할지 먼저 설명한다"고 하셨다.', '첫째 줄', ''), ('ㄴ. 기계만 다루는 일인 줄 알았는데, 환자와 말하는 시간이 길었다.', '둘째 줄', ''),
                           ('ㄷ. 이 일은 정말 멋진 직업이다.', '넣지 않음', '내 느낌입니다.'), ('ㄹ. 방사선사가 되려면 어떤 과정을 거치는지 찾아보기.', '셋째 줄', ''),
                           ('ㅁ. 그분은 아마 이 일을 좋아하시는 것 같다.', '넣지 않음', '내 짐작입니다.')])}],
    '8': [{'kind': 'choose', 'title': '도전 둘째 · 숫자를 부풀리지 않기', 'opts': ['○', '✕'], 'ask': '서아가 센 것은 "지난달 공지 여섯 건 가운데 두 건이 하루 만에 지워졌다"입니다. 이 3으로 말할 수 있으면 ○.',
           'items': items([('ㄱ. 지난달 공지의 3분의 1이 하루 만에 지워졌습니다.', '○', ''), ('ㄴ. 칠판 공지는 늘 3분의 1씩 사라집니다.', '✕', '한 달의 기록으로 "늘"이라 말할 수 없습니다.'),
                           ('ㄷ. 공지가 맨날 지워집니다.', '✕', '부풀린 말입니다.'), ('ㄹ. 지난달 여섯 건 가운데 두 건이 하루 만에 지워졌습니다.', '○', '')])}],
    '9': [{'kind': 'choose', 'title': '해 보기 · 질문 듣고 고르기', 'opts': ['프렙', '아하', '크립'], 'ask': '다음 질문에는 무엇이 어울릴까요?',
           'items': items([('ㄱ. "그 분야에 관심을 갖게 된 계기는 무엇입니까?"', '프렙', ''), ('ㄴ. "진로를 정하지 못한 친구에게 무엇부터 해 보라고 하겠습니까?"', '아하', ''),
                           ('ㄷ. 동아리 회의가 끝나 갈 때, 실험실 보안경이 모자라는 것을 알고 있다.', '크립', '')])}],
    '10': [{'kind': 'choose', 'title': '해 보기 · 센 것인가, 아닌가', 'opts': ['센 것', '센 것 아님'], 'ask': "경험카드의 '센 것' 칸에 넣을 수 있는 것을 고르세요.",
            'items': items([('A. 열심히 노력했다.', '센 것 아님', ''), ('B. 책 두 권을 읽고 무늬 세 가지를 더했다.', '센 것', ''), ('C. 많은 친구들이 좋아했다.', '센 것 아님', ''), ('D. 친구 한 명에게 전과 후에 같은 질문을 했다.', '센 것', '')])}],
    '11': [{'kind': 'choose', 'title': '해 보기 · 있다, 비어 있다', 'opts': ['사실과 생각', '이해와 행동', '손실과 이익'], 'ask': '어느 쌍으로 살펴야 할지 고르세요. 세 말 모두 그 쌍이 비어 있습니다.',
            'items': items([('ㄱ. "다들 인터뷰 끝나면 바로 적어 주세요. 오늘부터요!"', '이해와 행동', '이해 쪽(이유와 방법)이 비어 있습니다.'),
                            ('ㄴ. "칠판 공지가 하루 만에 지워집니다. 그래서 게시판에 달력을 붙이자고 제안합니다. 그러면 모두 미리 준비할 수 있습니다."', '손실과 이익', '손실이 비어 있습니다.'),
                            ('ㄷ. "저는 끈기가 있는 사람입니다. 어려워도 포기하지 않기 때문입니다."', '사실과 생각', '사실 쪽(3)이 비어 있습니다.')])}],
    '12': [{'kind': 'choose', 'title': '해 보기 · 어느 칸을 묻나?', 'opts': [f['q'] for f in followups], 'ask': '꼬리질문이 다섯 가지 가운데 무엇인지 고르세요.',
            'items': items([('ㄱ. "종이 설문은 어떻게 돌렸나요? 같은 사람이 두 번 답할 수는 없었나요?"', '정말입니까?', '3 증명을 묻습니다.'),
                            ('ㄴ. "그 일 뒤로 숫자를 다루는 방식이 달라졌나요?"', '그래서 무엇이 달라집니까?', '1의 쓸모를 묻습니다.'),
                            ('ㄷ. "다른 활동에서도 그런 선택을 한 적이 있나요?"', '다른 예는 없습니까?', '3 증명 하나 더를 묻습니다.')])}],
}

# ---------- AI와 겨루기 ----------
AIsec = B[B.find('## AI와 겨루기'):B.find('## 12장 ')]
aiQuestion = re.search(r'질문: "(.+?)"', AIsec).group(1)
aiLines = [l for l in quote_lines(AIsec) if re.match(r'^[ㄱ-ㅂ]\. ', l)][:6]
aiTraps = [{'name': r[0], 'looks': r[1], 'ask': r[2]} for r in table_rows(block(AIsec, '### 따져 볼 다섯 가지'))]
aiAns = ['걸리는 것 없음', '출처 없는 권위', '일부를 전체로', '겁주기', '지어낸 자료', '걸리는 것 없음']
aiWhy = ['1처럼 보이지만 질문에 답하지 않습니다.', '누가, 어디서 말했는지 없습니다.', '"모든 학교"라고 했습니다.', '손실의 실제 크기가 없습니다.', '직접 찾아 확인하기 전에는 3으로 쓰지 않습니다.', '1 다시 주장이지만, 앞의 문장들에 기대고 있습니다.']
aiItems = [{'t': t, 'ans': [a], 'why': w} for t, a, w in zip(aiLines, aiAns, aiWhy)]
keyLine = 'AI도 1, 2, 3을 모두 내놓을 수 있습니다. 하지만 그 3이 정말인지 확인하는 일, 그리고 내가 직접 겪고 센 3은 AI가 대신해 주지 못합니다.'
assert keyLine in B

WHY = B[B.find('## 왜 삼지작법인가'):B.find('### 이 책으로 가는 길')]
about = {'who': block(WHY, '### 학교생활기록부는 누가 쓰는가'), 'ai': block(WHY, '### AI가 다 써 주는 시대에'), 'origin': block(WHY, '### 어디에서 왔을까'),
         'what': block(WHY, '### 삼지작법은 무엇인가'), 'use': block(WHY, '### 어디에 쓸까')}
first = block(B, '## 먼저 말해 봅니다', r'\n---|\n# ')
again = [r[0] for r in table_rows(block(B, '## 이 책을 마치며', r'\n---'))]
recordForm = [r[0] for r in table_rows(block(B, '## 부록 2 · 선생님께 드리는 활동 기록', r'\n> |\n### '))]
expCard = ['경험 한 줄', '센 것', '고른 것과 버린 것', '전과 후']

data = {
    'meta': {'title': '1·2·3 학생부 말하기 자료 한 벌', 'edition': '중급 · 중3~고3 학생부', 'asof': '2026-12-13 1판',
             'status': '저자 확인 전. 문장은 「55 전체 원고 (2026-12-13 3판)」과 「52 카드 원고 (2026-12-13 4판)」에서 뽑았다. src가 book인 문장은 원고와, card인 문장(동백꽃 세트)은 카드 원고와 글자까지 같아야 한다.',
             'bookTitle': '삼장법사에게 배우는 1·2·3 학생부 말하기', 'bookSub': '활동하고, 경험 기록하고, 내 생각을 말하기 연습', 'grade': '중급',
             'foot': '삼지작법, 옛 불교 논리학에서 온 세 마디 말하기', 'author': '강호주', 'talkSeconds': 30, 'talkFromLevel': 9},
    'codes': [{'no': 1, 'name': '주장', 'where': '내 생각', 'color': '#C62828', 'q': '"그래서 하고 싶은 말이 무엇인가요?"'},
              {'no': 2, 'name': '근거', 'where': '그렇게 생각한 까닭', 'color': '#1565C0', 'q': '"왜 그렇게 생각하나요?"'},
              {'no': 3, 'name': '증명', 'where': '누구나 확인할 수 있는 것', 'color': '#2E7D32', 'q': '"정말인가요? 보여 주세요."'}],
    'cellQ': {'주장': '"그래서 무엇을 주장합니까?"', '근거': '"왜 그렇습니까?"', '증명': '"정말입니까? 보여 주세요."', '다시 주장': '"그래서 결국 무엇을 주장합니까?"',
              '행동': '"나에게 무엇을 하라는 겁니까?"', '이유': '"왜 해야 합니까?"', '방법': '"어떻게 하면 됩니까?"', '다시 행동': '"언제, 무엇부터 하면 됩니까?"',
              '문제 상황': '"지금 무엇이 불편합니까? 내가 왜 들어야 합니까?"', '손실': '"그대로 두면 누가 무엇을 잃습니까?"', '아이디어': '"그래서 무엇을 하자는 겁니까?"', '이익': '"그렇게 하면 누가 무엇을 얻습니까?"'},
    'codeCells': {'1-2-3-1': ['주장', '근거', '증명', '다시 주장'], '1-2-2-1': ['행동', '이유', '방법', '다시 행동'], '3-2-1-2': ['문제 상황', '손실', '아이디어', '이익']},
    'levels': levels, 'sets': sets, 'exercises': exercises,
    'aliases': [{'name': '프렙', 'en': 'P · R · E · P', 'words': 'Point · Reason · Example · Point', 'code': '1-2-3-1', 'level': 6, 'who': '저팔계'},
                {'name': '아하', 'en': 'A · W · H · A', 'words': 'Action · Why · How · Action', 'code': '1-2-2-1', 'level': 7, 'who': '손오공'},
                {'name': '크립', 'en': 'C · R · I · B', 'words': 'Condition · Risk · Idea · Benefit', 'code': '3-2-1-2', 'level': 8, 'who': '사오정'}],
    'checks': checks, 'checkRule': '두 쪽이 모두 있으면 있다, 한쪽이라도 없으면 비어 있다. 점수는 매기지 않는다', 'checkName': '균형체크', 'checkIcon': '흑백 세로 태극(점 없음)',
    'followups': followups, 'expCard': expCard, 'recordForm': recordForm,
    'd5': d5cards, 'd5Questions': questions,
    'aiQuestion': aiQuestion, 'aiLines': aiLines, 'aiTraps': aiTraps, 'aiItems': aiItems, 'keyLine': keyLine,
    'about': about, 'first': first, 'againCheck': again,
    'decks': [{'no': 1, 'name': '토크코드 덱', 'levels': '1~5', 'count': 41}, {'no': 2, 'name': '세 코드 덱', 'levels': '6~12', 'count': 54}, {'no': 3, 'name': '5D 질문 덱', 'levels': '9~12, 마지막 도전', 'count': 54}],
}

# ---------- 대조 검사: 문장이 원고에 글자까지 있는가 ----------
miss = []
for s in sets:
    src_text = C if s['id'] == 'camellia' else B
    for k, c in list(s['cards'].items()) + list(s['traps'].items()):
        if c['text'] not in src_text:
            miss.append((s['id'], k, c['text']))
for L in levels:
    for k in ('scene', 'read', 'close'):
        if L['book'][k] and L['book'][k][:40] not in B:
            miss.append(('level', L['l'], k))
for q in questions:
    if q['q'] not in B:
        miss.append(('5D', q['id'], q['q']))
for ex in exercises.values():
    for e in ex:
        for it in e.get('items', []):
            t = re.sub(r'^[ㄱ-ㅎA-D]\. ', '', it['t']).strip('"')
            if t not in B and t not in C:
                miss.append(('ex', t))
os.makedirs(OUT, exist_ok=True)
json.dump(data, open(os.path.join(OUT, 'sets.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(os.path.join(OUT, 'data.js'), 'w', encoding='utf-8').write('window.DATA=' + json.dumps(data, ensure_ascii=False) + ';\n')
print('levels', len(levels), 'sets', [(s['id'], len(s['cards']), len(s['traps'])) for s in sets], 'questions', len(questions))
print('원고와 다른 문장', len(miss))
for m in miss:
    print('  ', m)

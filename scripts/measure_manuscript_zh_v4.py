# -*- coding: utf-8 -*-
import io, json, re, hashlib, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
p = os.path.join(ROOT, '阶段3-MSHA法定立即报告', 'Manuscript_zh_v4_中国安全科学学报.md')
raw = open(p, 'rb').read()
t = raw.decode('utf-8')
lines = t.splitlines()

m = {}
m['path'] = p
m['bytes'] = len(raw)
m['sha256'] = hashlib.sha256(raw).hexdigest()
m['lines'] = len(lines)
m['chars'] = len(t)
m['non_whitespace_chars'] = len(re.sub(r'\s', '', t))

# Chinese abstract
zh_start = t.index('## 摘要')
zh_end = t.index('**关键词：**')
zh_abs = t[zh_start + len('## 摘要'):zh_end].strip()
m['abstract_zh_chars_nonws'] = len(re.sub(r'\s', '', zh_abs))
m['abstract_zh_chinese_chars'] = len(re.findall(r'[\u4e00-\u9fff]', zh_abs))
m['abstract_zh_four_parts'] = all(k in zh_abs for k in ['【目的】', '【方法】', '【结果】', '【结论】'])
kw_zh_line = [l for l in lines if l.startswith('**关键词：**')][0]
m['keywords_zh'] = [x.strip(' 。') for x in kw_zh_line.replace('**关键词：**', '').split('，') if x.strip(' 。')]
m['keywords_zh_n'] = len(m['keywords_zh'])
m['keywords_zh_first'] = m['keywords_zh'][0]

# English abstract
en_start = t.index('## Abstract')
en_end = t.index('**Keywords:**')
en_abs = t[en_start + len('## Abstract'):en_end].strip()
en_abs_plain = re.sub(r'\*\*[^*]+\*\*', ' ', en_abs)
words = re.findall(r"[A-Za-z][A-Za-z'\-]*|\d[\d,\.\-]*", en_abs_plain)
m['abstract_en_words'] = len(words)
m['abstract_en_sections'] = all(k in en_abs for k in ['**Purpose:**', '**Methods:**', '**Results:**', '**Conclusion:**'])
kw_en_line = [l for l in lines if l.startswith('**Keywords:**')][0]
m['keywords_en'] = [x.strip(' .') for x in kw_en_line.replace('**Keywords:**', '').strip().split(';') if x.strip(' .')]
m['keywords_en_n'] = len(m['keywords_en'])

# word-like count (Chinese chars + alphanumeric tokens)
m['word_like'] = len(re.findall(r'[\u4e00-\u9fff]', t)) + len(re.findall(r'[A-Za-z0-9]+(?:[\.\-][A-Za-z0-9]+)*', t))

# punctuation
m['punct_semicolon'] = t.count('；')
m['punct_dash'] = t.count('——')
m['punct_ellipsis'] = t.count('……')
m['punct_quotes'] = t.count('“')

# tables
pairs = re.findall(r'^表 (\d+) [^\n]*\n\n\*\*Table (\d+)\*\*', t, flags=re.M)
m['table_titles_zh'] = [a for a, b in pairs]
m['table_titles_en'] = re.findall(r'^\*\*Table (\d+)\*\*', t, flags=re.M)
m['table_pairs_ok'] = all(a == b for a, b in pairs) and len(pairs) == 5

# figures
m['figure_legends'] = re.findall(r'^\*\*Figure (\d+)\*\*', t, flags=re.M)

# references
ref_start = t.index('## 参考文献')
ref_end = t.index('## 图注')
ref_block = t[ref_start:ref_end]
refs = re.findall(r'^\[(\d+)\]', ref_block, flags=re.M)
m['ref_n'] = len(refs)
m['ref_ids'] = [int(x) for x in refs]

# citations in body (before references)
body = t[:ref_start]
cites = [int(x) for x in re.findall(r'\[(\d+)\]', body)]
first_order = []
for c in cites:
    if c not in first_order:
        first_order.append(c)
m['cite_mentions'] = len(cites)
m['cite_first_order'] = first_order
m['cite_first_order_strict'] = first_order == list(range(1, len(refs) + 1))
m['refs_all_cited'] = sorted(set(cites)) == list(range(1, len(refs) + 1))
m['self_cite_ids'] = [8, 9, 15]
m['self_cite_counts'] = {str(i): cites.count(i) for i in [8, 9, 15]}
m['self_cite_names_in_refs'] = {k: (k in ref_block) for k in ['中国安全科学学报', '付恩三', '李敏', '张国玮']}

# abstract numbers present in body (excluding abstract paragraph)
body_wo_abs = body.replace(zh_abs, ' ')
abs_nums = set(re.findall(r'\d[\d ,\.]*\d|\d', zh_abs))
missing = []
for n in sorted(abs_nums, key=len, reverse=True):
    n2 = n.strip(' ,.')
    if not n2:
        continue
    if n2 not in body_wo_abs and n2 not in en_abs:
        missing.append(n2)
m['abstract_num_tokens_missing_from_body'] = missing

# declarations
m['declarations'] = {k: (k in t) for k in ['伦理声明', '数据与代码可用性', '利益冲突', '基金', '作者贡献', 'AI使用披露']}
m['authors_order'] = ('杨卫华，王呈瑄' in t and '通信作者：** 王呈瑄' in t)
m['email_corresponding'] = ('16263597@cumt.edu.cn' in t)

# derived arithmetic checks against results_stage2.json
res = json.load(open(os.path.join(ROOT, '阶段2-MSHA法定立即报告', 'results_stage2.json'), encoding='utf-8'))
cat = {r['category']: r for r in res['main_category_table']}
top4 = sum(cat[c]['n'] for c in ['ROOF FALL', 'SERIOUS INJURY', 'HOISTING', 'MINE FIRE'])
m['derived_top4_n'] = top4
m['derived_top4_share_pct'] = round(top4 / cat['TOTAL']['n'] * 100, 2)
m['derived_top4_in_text'] = ('6 981' in t and '83.34' in t)
m['derived_top4_share_matches'] = (top4 == 6981 and m['derived_top4_share_pct'] == 83.34)
coal = cat['TOTAL']['coal_n']; metal = cat['TOTAL']['metal_n']
m['derived_coal_metal_n'] = [coal, metal]
for c, r in cat.items():
    if c == 'TOTAL':
        continue
    if r['coal_n'] / coal * 100 > 0.005 and ('%0.2f' % (r['coal_n'] / coal * 100)) not in t:
        pass
m['tables_expected_5'] = (m['table_titles_zh'] == ['1', '2', '3', '4', '5'])
m['figures_expected_3'] = (m['figure_legends'] == ['1', '2', '3'])
m['sha_sha256_16'] = hashlib.sha256(raw).hexdigest()[:16]

out = os.path.join(os.path.dirname(p), 'measure_manuscript_zh_v4.json')
with io.open(out, 'w', encoding='utf-8') as f:
    json.dump(m, f, ensure_ascii=False, indent=1)
print('written', out)
for k in ['bytes', 'lines', 'chars', 'non_whitespace_chars', 'abstract_zh_chars_nonws', 'abstract_zh_chinese_chars',
          'abstract_en_words', 'keywords_zh_n', 'keywords_en_n', 'table_titles_zh', 'figure_legends', 'ref_n',
          'cite_first_order', 'cite_first_order_strict', 'refs_all_cited', 'self_cite_counts',
          'abstract_num_tokens_missing_from_body', 'declarations', 'authors_order', 'email_corresponding',
          'derived_top4_n', 'derived_top4_share_pct', 'derived_top4_share_matches',
          'punct_semicolon', 'punct_dash', 'punct_ellipsis', 'punct_quotes']:
    print(k, '=', m[k])



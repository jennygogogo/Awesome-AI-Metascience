#!/usr/bin/env python3
"""Generate both README editions from the same catalogue (Python 3, no packages)."""

import argparse
import html
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]

SECTIONS = {
    'impact': {
        'en': 'How AI changes science', 'zh': 'AI 如何改变科学',
        'intro_en': 'Evidence on how researchers use AI, and what changes in scientific work, knowledge and institutions.',
        'intro_zh': '关注研究者如何使用 AI，以及科研活动、知识生产和科学制度随之发生的变化。',
        'subs': [
            ('adoption', 'Adoption and AI-assisted writing', 'AI 采用与辅助写作'),
            ('productivity', 'Productivity and the organization of research', '科研生产力与组织方式'),
            ('knowledge', 'Knowledge exploration and scientific diversity', '知识探索与科学多样性'),
            ('inequality', 'Access, geography and language', '资源获取、地理与语言差异'),
            ('publishing', 'Publishing and peer-review institutions', '学术出版与同行评审制度'),
            ('integrity', 'Research integrity and the scholarly record', '科研诚信与学术记录'),
        ]},
    'evaluation': {
        'en': 'AI for scientific evaluation', 'zh': 'AI 理解、测量与评价科学贡献',
        'intro_en': 'Can AI assess research quality, novelty, impact and the strength of evidence? These studies examine both its performance and the validity of the reference measures.',
        'intro_zh': 'AI 能否判断研究质量、新颖性、影响力与证据强度？这里既关注模型表现，也关注用于比较的参照究竟测量了什么。',
        'subs': [
            ('quality', 'Research quality, impact and replicability', '研究质量、影响与可复现性'),
            ('novelty', 'Novelty, originality and scientific contribution', '新颖性、原创性与科学贡献'),
            ('peer-review', 'Peer review and scientific feedback', '同行评审与科研反馈'),
            ('reliability', 'Bias, reliability and sensitivity', '偏见、可靠性与敏感性'),
            ('benchmarks', 'Evaluation datasets and benchmarks', '评价数据集与评测基准'),
        ]},
    'capabilities': {
        'en': 'Scientific agents and research capabilities', 'zh': '科研智能体与科学发现能力',
        'intro_en': 'Systems that carry out parts of research, and studies that test what they can actually do. The emphasis is on research processes and evaluation, with a few historical starting points.',
        'intro_zh': '整理能够承担部分科研任务的系统，以及检验这些能力的研究。重点是科研过程和评测，也保留少量早期奠基工作。',
        'subs': [
            ('agents', 'Scientific agents and automated research', '科研智能体与自动化研究'),
            ('ideas', 'Ideas, hypotheses and experimental reasoning', '研究想法、假设与实验推理'),
            ('reasoning', 'Scientific reasoning', '科学推理'),
            ('literature', 'Literature search and synthesis', '文献检索与综合'),
            ('benchmarks', 'Research capability benchmarks', '科研能力评测基准'),
        ]},
    'methods': {
        'en': 'AI methods and data for metascience', 'zh': '科学学研究的 AI 方法与数据',
        'intro_en': 'Methods for turning papers and citation records into research data, together with tools for carrying out metascientific analyses.',
        'intro_zh': '把论文和引文记录转化为研究数据的方法，以及支持科学学分析的工具与数据基础。',
        'subs': [
            ('workflows', 'Metascience workflows and reviews', '科学学工作流与方法综述'),
            ('representations', 'Scientific document representations', '科学文献表征'),
            ('citations', 'Citation context and the evolution of claims', '引文语境与科学论断演化'),
            ('extraction', 'Information extraction and evidence synthesis', '信息提取与证据综合'),
            ('data', 'Scholarly graphs and research corpora', '学术图谱与文献语料'),
        ]},
    'foundations': {
        'en': 'Foundations of metascience and research measurement', 'zh': '科学学与科研测量基础',
        'intro_en': 'Selected background on the questions and measures used throughout this collection. These works do not all study AI; they help frame what counts as progress, contribution and reliable evidence.',
        'intro_zh': '精选与本仓库问题和测度直接相关的基础文献。它们不都涉及 AI，但有助于理解科学进步、科学贡献和可靠证据应当如何界定。',
        'subs': [
            ('overviews', 'Overviews and empirical methods', '领域综述与实证方法'),
            ('measurement', 'Novelty, disruption and responsible evaluation', '新颖性、颠覆性与审慎评价'),
        ]},
}

TYPE_LABELS = {
    'en': {'preprint': 'Preprint', 'report': 'Report', 'perspective': 'Perspective', 'review': 'Review'},
    'zh': {'preprint': '预印本 / 工作论文', 'report': '报告', 'perspective': '观点', 'review': '综述'},
}


def cell(text):
    return html.escape(str(text), quote=False).replace('|', '&#124;').replace('\n', ' ')


def link(label, url):
    return f'[{cell(label)}]({url})'


def load_catalogue():
    catalogue = json.loads((ROOT / 'data/papers.json').read_text(encoding='utf-8'))
    resources = json.loads((ROOT / 'data/resources.json').read_text(encoding='utf-8'))
    papers = catalogue['papers']
    seen = {k: set() for k in ('id', 'doi', 'arxiv_id', 'url', 'title')}
    for paper in papers:
        for field in ('id', 'title', 'year', 'venue', 'publication_type', 'url', 'category', 'subcategory', 'summary_en', 'summary_zh', 'source_urls', 'verified_on'):
            if not paper.get(field):
                raise ValueError(f'Missing {field}: {paper.get("title")}')
        if paper['category'] not in SECTIONS:
            raise ValueError(f'Unknown category: {paper["category"]}')
        if paper['subcategory'] not in {x[0] for x in SECTIONS[paper['category']]['subs']}:
            raise ValueError(f'Unknown subcategory: {paper["title"]}')
        if not 1900 <= paper['year'] <= int(catalogue['updated'][:4]):
            raise ValueError(f'Invalid year: {paper["title"]}')
        for field, values in seen.items():
            value = paper.get(field)
            if value:
                normalized = re.sub(r'\W+', '', str(value)).lower()
                if normalized in values:
                    raise ValueError(f'Duplicate {field}: {value}')
                values.add(normalized)
        for url in [paper['url'], *paper['source_urls'], paper.get('code_url'), paper.get('data_url')]:
            if url and (urlparse(url).scheme not in ('http', 'https') or not urlparse(url).netloc or re.search(r'\s', url)):
                raise ValueError(f'Invalid URL: {url}')
    return catalogue, resources


def render(catalogue, resources, lang):
    zh = lang == 'zh'
    papers = catalogue['papers']
    counts = Counter(p['category'] for p in papers)
    date = catalogue['updated']
    lines = ['<!-- Generated by scripts/build_readme.py from data/papers.json and data/resources.json. -->',
             '<div align="center">', '',
             '<img src="assets/logo.svg" alt="AI Metascience logo" width="128">', '',
             '<h1>Awesome AI Metascience</h1>', '',
             '**AI 如何改变科学？它能否理解、测量和评价科学贡献？**' if zh else '**How is AI changing science? Can it understand, measure and evaluate scientific contributions?**', '',
             '[English](README.md) · **简体中文**' if zh else '**English** · [简体中文](README.zh-CN.md)', '',
             f'[![Publications](https://img.shields.io/badge/Publications-{len(papers)}-4338ca)](#contents)',
             f'[![Resources](https://img.shields.io/badge/Resources-{len(resources["resources"])}-0f766e)](#resources)',
             f'[![Updated](https://img.shields.io/badge/Updated-{date.replace("-", "--")}-475569)](#updates)',
             '[![Contributions welcome](https://img.shields.io/badge/Contributions-welcome-16a34a)](#contributing)', '',
             '</div>', '']
    if zh:
        lines += ['这个仓库关注 AI 与科学学交叉处的两个问题：**AI 的使用如何改变科研活动与科学发展？AI 能否理解、测量和评价科学贡献？**', '',
                  '这里汇集相关论文、报告、数据集、评测基准与工具，也收录科研智能体、科学文本分析和科学学测量的代表性工作。每篇文献附有一句简介，方便读者找到值得进一步阅读的内容。', '',
                  '两个专题仓库正在建设中，本页提供完整的首版目录：', '']
    else:
        lines += ['This collection starts with two questions: **How does AI change scientific work and the development of knowledge? Can AI understand, measure and evaluate scientific contributions?**', '',
                  'It brings together research papers, reports, datasets, benchmarks and tools from metascience, scientometrics and research on scientific AI. Work on research agents, scientific text analysis and research measurement provides the wider context. Each entry has a short note to help you decide what to read.', '',
                  'Two companion catalogues are being developed. The initial collection is available in full on this page:', '']
    lines += ['| ' + ('专题 | 主要问题 |' if zh else 'Companion catalogue | Focus |'), '| --- | --- |',
              '| [Awesome AI Impact on Science](https://github.com/jennygogogo/Awesome-AI-Impact-on-Science) | ' + ('AI 如何改变科研行为、知识生产和科学制度。' if zh else 'Changes in research practice, knowledge production and scientific institutions.') + ' |',
              '| [Awesome AI for Scientific Evaluation](https://github.com/jennygogogo/Awesome-AI-for-Scientific-Evaluation) | ' + ('AI 对科学贡献的理解、测量和评价能力。' if zh else 'AI’s ability to understand, measure and assess scientific contributions.') + ' |', '',
              '<a id="updates"></a>', '## ' + ('更新' if zh else 'Updates'), '',
              f'- **{date}** — ' + (f'发布中英双语首版，收录 **{len(papers)} 篇文献**及 **{len(resources["resources"])} 个资源入口**。' if zh else f'Initial bilingual collection: **{len(papers)} publications** and **{len(resources["resources"])} resource entries**.'), '',
              '<a id="contents"></a>', '## ' + ('目录' if zh else 'Contents'), '',
              '| ' + ('方向 | 文献数 |' if zh else 'Research area | Publications |'), '| --- | ---: |']
    for key, section in SECTIONS.items():
        lines.append(f'| [{section[lang]}](#{key}) | {counts[key]} |')
    lines += ['', '[从哪里开始读](#start-here) · [数据、基准与工具](#resources) · [收录范围](#scope) · [参与维护](#contributing)' if zh else '[Where to start](#start-here) · [Datasets, benchmarks and tools](#resources) · [Scope](#scope) · [Contributing](#contributing)', '',
              '<a id="start-here"></a>', '## ' + ('从哪里开始读' if zh else 'Where to start'), '']
    guide = [
        ('Science of science', 'An introduction to the field', '了解科学学的基本问题'),
        ('Data, measurement and empirical methods in the science of science', 'Choosing data and measures', '理解数据、测量和研究设计'),
        ('Quantifying the use and potential benefits of artificial intelligence in scientific research', 'Measuring AI use in science', '测量 AI 在科学中的使用及其关联'),
        ('Artificial intelligence tools expand scientists’ impact but contract science’s focus', 'Individual gains and collective change', '区分个人收益与科学整体的变化'),
        ('Can ChatGPT evaluate research quality?', 'A starting point for AI-based research assessment', '从具体案例理解 AI 科研评价'),
        ('SciSciGPT: advancing human–AI collaboration in the science of science', 'AI-assisted metascience in practice', '了解 AI 辅助科学学研究的实践'),
    ]
    index = {p['title']: p for p in papers}
    for title, en, cn in guide:
        p = index[title]
        lines.append(f'- **{cn if zh else en}** — {link(title, "#"+p["id"])} ({p["year"]}).')
    lines += ['', ('下列各节按年份从新到旧排列，同年按题名排序。预印本、报告、观点与综述均有标注；未标注类型的是期刊或会议研究论文。入口推荐重复指向同一条目，不重复计数。' if zh else 'Within each subsection, entries are sorted by year, then title. Preprints, reports, perspectives and reviews are labelled; other entries are journal or conference research papers. Reading-guide links point to the same records and are not counted twice.'), '']
    for key, section in SECTIONS.items():
        lines += [f'<a id="{key}"></a>', f'## {section[lang]}', '', section['intro_'+lang], '']
        if key == 'evaluation':
            lines += [('新颖性、颠覆性、引用影响和专家评价不是同一概念。这里按原研究的任务与参照归类，不把一种指标上的表现直接解释为对所有科学贡献的理解。' if zh else 'Novelty, disruption, citation impact and expert judgement are different targets. Entries describe the task and reference used in the study; performance on one is not treated as evidence of mastery of the others.'), '']
        populated = [(sub, en, cn) for sub, en, cn in section['subs'] if any(p['category'] == key and p['subcategory'] == sub for p in papers)]
        lines += [' · '.join(f'[{cn if zh else en}](#{key}-{sub})' for sub, en, cn in populated), '']
        for sub, en, cn in populated:
            lines += [f'<a id="{key}-{sub}"></a>', f'### {cn if zh else en}', '',
                      '| ' + ('文献 | 发表信息 | 内容简介 |' if zh else 'Publication | Venue / status | What it covers |'), '| --- | --- | --- |']
            subset = sorted((p for p in papers if p['category'] == key and p['subcategory'] == sub), key=lambda p: (-p['year'], p['title'].lower()))
            for p in subset:
                title = f'<a id="{p["id"]}"></a>' + link(p['title'], p['url'])
                artifacts = []
                if p.get('code_url') and p.get('code_url') == p.get('data_url'):
                    artifacts.append(link('代码与数据' if zh else 'Code & data', p['code_url']))
                else:
                    if p.get('code_url'): artifacts.append(link('代码' if zh else 'Code', p['code_url']))
                    if p.get('data_url'): artifacts.append(link('数据' if zh else 'Data', p['data_url']))
                if artifacts: title += '<br>' + ' · '.join(artifacts)
                venue = cell(p['venue']) + f' · {p["year"]}'
                kind = TYPE_LABELS[lang].get(p['publication_type'])
                if kind: venue += '<br>' + kind
                lines.append(f'| {title} | {venue} | {cell(p["summary_"+lang])} |')
            lines += ['']
        lines += ['[返回目录](#contents)' if zh else '[Back to contents](#contents)', '']
    lines += ['<a id="resources"></a>', '## ' + ('数据、基准与工具' if zh else 'Datasets, benchmarks and tools'), '',
              ('以下是可直接使用的资源入口。部分资源对应上文论文；此处单列便于查找，不增加文献计数。访问条件与使用范围以各资源说明为准。' if zh else 'Direct entry points for research. Some resources accompany papers listed above and are shown again for convenience, without adding to the publication count. Check each project’s documentation for access and reuse terms.'), '']
    for group, en, cn in [('data','Scholarly data','学术数据'),('benchmarks','Datasets and benchmarks','数据集与评测基准'),('tools','Research tools','研究工具')]:
        rows = [r for r in resources['resources'] if r['group'] == group]
        if not rows: continue
        lines += [f'### {cn if zh else en}', '', '| ' + ('资源 | 用途 |' if zh else 'Resource | Useful for |'), '| --- | --- |']
        for r in rows:
            name = link(r['name'], r['url'])
            if r.get('docs_url'): name += '<br>' + link('说明' if zh else 'Documentation', r['docs_url'])
            lines.append(f'| {name} | {cell(r["description_"+lang])} |')
        lines += ['']
    lines += ['<a id="scope"></a>', '## ' + ('收录范围' if zh else 'Scope'), '']
    if zh:
        lines += ['优先收录能够帮助理解科研行为、科学知识、评价与科研制度的研究，以及可用于这些问题的方法和资源。科研智能体只选择与通用科研过程或能力评测直接相关的工作；各学科应用模型不逐一罗列。', '',
                  '同一研究的预印本与正式发表版本通常合并为一条，以已核实的正式版本为主。简介依据原论文摘要、正文或官方报告撰写；相关性、因果识别、自报收益和模型评测在表述上加以区分。收录表示与主题有关，并不代表认可所有结论。', '',
                  '这是一次广泛检索形成的首版目录，仍会有遗漏，并非穷尽性的系统综述。核查来源和版本说明保留在[结构化目录](data/papers.json)中，检索范围见[维护说明](CONTRIBUTING.md)。', '']
    else:
        lines += ['We prioritize work that helps explain scientific behaviour, knowledge, evaluation and institutions, together with methods and resources for studying them. The scientific-agent section focuses on general research processes and capability evaluation; it is not a catalogue of every application model.', '',
                  'A preprint and its published version normally share one entry, with the verified publication as the main reference. Notes are based on primary abstracts, papers or official reports. They distinguish associations from causal evidence, self-reported benefits from measured outcomes, and evaluation scores from scientific validity. Inclusion signals relevance, not endorsement of every conclusion.', '',
                  'This is a broadly researched initial collection, with inevitable gaps, rather than an exhaustive systematic review. Source and version notes are retained in the [structured catalogue](data/papers.json); the search coverage is described in the [maintenance notes](CONTRIBUTING.md).', '']
    lines += ['<a id="contributing"></a>', '## ' + ('参与维护' if zh else 'Contributing'), '']
    if zh:
        lines += ['欢迎通过 [Issue](https://github.com/jennygogogo/Awesome-AI-Metascience/issues) 或 Pull Request 补充文献、纠正信息。请提供原文链接、发表状态、建议分类，以及一两句说明它与本仓库的关系。两种语言都可以。', '',
                  '中英文页面使用同一份目录生成，更新方法见 [CONTRIBUTING.md](CONTRIBUTING.md)。引用具体研究时，请引用原始文献。', '',
                  '页面组织参考了 [Awesome DNA Foundation Models](https://github.com/QIANJINYDX/Awesome-DNA-Foundation-Models)。感谢所有开放论文、数据和工具的研究者。', '']
    else:
        lines += ['Suggestions and corrections are welcome through an [issue](https://github.com/jennygogogo/Awesome-AI-Metascience/issues) or pull request. Include the primary link, publication status, a suggested section and a sentence or two explaining the connection to this collection. English and Chinese contributions are both welcome.', '',
                  'The English and Chinese pages are generated from one catalogue. See [CONTRIBUTING.md](CONTRIBUTING.md) for the update process. Please cite the original sources when using the research listed here.', '',
                  'The page structure takes inspiration from [Awesome DNA Foundation Models](https://github.com/QIANJINYDX/Awesome-DNA-Foundation-Models). Thanks to the researchers who make their papers, data and tools available.', '']
    return '\n'.join(lines)


def check_links(name, content):
    anchors = re.findall(r'<a id="([^"]+)"', content)
    if len(anchors) != len(set(anchors)):
        raise ValueError(f'Duplicate anchors in {name}')
    for target in re.findall(r'\]\(([^)]+)\)', content):
        if target.startswith('#') and target[1:] not in anchors:
            raise ValueError(f'Broken anchor in {name}: {target}')
        if not target.startswith(('http://', 'https://', '#')) and not (ROOT / target).is_file():
            raise ValueError(f'Broken relative link in {name}: {target}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check that generated files match the catalogue without writing them.')
    args = parser.parse_args()
    catalogue, resources = load_catalogue()
    outputs = {name: render(catalogue, resources, lang) for name, lang in [('README.md', 'en'), ('README.zh-CN.md', 'zh')]}
    if not args.check:
        for name, content in outputs.items():
            (ROOT / name).write_text(content, encoding='utf-8')
    for name, content in outputs.items():
        if args.check and (not (ROOT / name).exists() or (ROOT / name).read_text(encoding='utf-8') != content):
            raise ValueError(f'{name} is out of date; run python scripts/build_readme.py')
        check_links(name, content)
    print(f'Validated {len(catalogue["papers"])} publications, {len(resources["resources"])} resources and both README editions.')


if __name__ == '__main__':
    main()

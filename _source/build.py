#!/usr/bin/env python3
"""Generate crawler-friendly, buildless GitHub Pages HTML from the catalog."""
from pathlib import Path
from html import escape as E
import json, re, posixpath, csv
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'_source'
SITE='https://bobyellow.github.io/'
WHU='https://jszy.whu.edu.cn/taoran/zh_CN/index.htm'
WR='https://jszy.whu.edu.cn/taoran/zh_CN/zhym/1678011/list/index.htm'
EN='https://sites.google.com/view/rantao/'
SCHOLAR='https://scholar.google.com/citations?user=WUk8QDAAAAAJ&hl=en'
GH='https://github.com/bobyellow'
ORCID='https://orcid.org/0000-0002-4618-1893'
PDF_PREFIX='https://jszy.whu.edu.cn/_resources/group1/M00/01/11/'
THEMES={'Geographic flows':('Geographic flow analysis','Spatial flow patterns, clustering, local association and interaction models.','geographic-flows'),
'Spatial statistics':('Spatial and spatiotemporal statistics','Local association, multivariate relationships and spatial change.','spatial-statistics'),
'GeoAI':('Geospatial artificial intelligence','Geographic machine learning, graph attention and AI-assisted cartography.','geoai'),
'Human dynamics':('Urban and human dynamics','Mobility, city networks, transportation and spatial disparities.','human-dynamics')}
pdf_links=json.loads((SRC/'pdf-links.json').read_text())
abstracts=json.loads((SRC/'abstracts.json').read_text())
def records(file,keys):
    return [dict(zip(keys,r)) for r in csv.reader((SRC/file).open(),delimiter='|') if r]
P=records('catalog.tsv','slug year theme title authors journal doi volume summary keywords repo pdfid'.split())
for p in P:
    p['authors']=p['authors'].split(';')
    p['keywords']=p['keywords'].split('; ')
    p['abstract']=abstracts.get(p['slug'],'')
    p['kind']='chapter' if p['slug'] in {'big-spatial-flow-chapter','incremental-k'} else 'article'
    p['language']='zh' if p['slug']=='mobility-autocorrelation-cn' else 'en'
    p['pdf']=PDF_PREFIX+pdf_links[p['pdfid']] if p['pdfid'] in pdf_links else ''
    p['localpdf']='papers/files/'+p['slug']+'.pdf' if (ROOT/'papers/files'/f"{p['slug']}.pdf").is_file() else ''
P.sort(key=lambda p:-int(p['year']))
BY={p['slug']:p for p in P}
M=records('methods.tsv','slug name subtitle question overview input output publications'.split())
for m in M:m['publications']=m['publications'].split(';')
NAV=[('Home','index.html'),('Research','research/index.html'),('Publications','publications/index.html'),('Methods','methods/index.html'),('Software','software/index.html'),('Tutorials','tutorials/index.html'),('People','people/index.html')]
REPOS=[('localBiT','Reciprocal bivariate spatial association','bit'),('FlowLISA','Local analysis of spatial flows','st-flowlisa'),('BiFlowLISA','Bivariate association for aggregated OD flows','biflowlisa'),('GeoGAT','Graph attention models for spatial data','geogat'),('Geographical-Gaussian-Process-Regression','Gaussian process models for geographic data','ggpr'),('flowAMOEBA','Irregular origin and destination cluster detection','flowamoeba')]
def href(path,current):
    if path.startswith(('http://','https://','mailto:','#')):return path
    target,sep,fragment=path.partition('#')
    rel=posixpath.relpath(target,posixpath.dirname(current) or '.')
    return rel+(('#'+fragment) if sep else '')
def link(label,path,current,cls=''):
    return f'<a{(" class="+chr(34)+E(cls)+chr(34)) if cls else ""} href="{E(href(path,current),quote=True)}">{E(label)}</a>'
def paperpath(p):return f"papers/{p['slug']}/index.html"
def methodpath(m):return f"methods/{m['slug']}/index.html"
def pubcitation(p):
    return f"{', '.join(p['authors'])} ({p['year']}). {p['title']}. {p['journal']}"+(f", {p['volume']}" if p['volume'] else '')+'.'+(f" https://doi.org/{p['doi']}" if p['doi'] else '')
def doi(p):return 'https://doi.org/'+p['doi']
def canonical(path):return SITE+path.removesuffix('index.html')
def filelink(p,current):
    if p['localpdf']:return link('Full-text PDF',p['localpdf'],current)
    return link('WHU PDF attachment',p['pdf'],current) if p['pdf'] else (link('Publisher page',doi(p),current) if p['doi'] else '')
def meta(p):
    parts=[('citation_title',p['title'])]+[('citation_author',a) for a in p['authors']]+[('citation_publication_date',p['year']),('citation_book_title' if p['kind']=='chapter' else 'citation_journal_title',p['journal'])]
    if p['doi']:parts.append(('citation_doi',p['doi']))
    if p['localpdf']:parts.append(('citation_pdf_url',SITE+p['localpdf']))
    match=re.fullmatch(r'(\d+)(?:\((\d+)\))?,\s*(.+)',p['volume'])
    if not match and p['kind']=='chapter' and re.fullmatch(r'\d+–\d+',p['volume']):
        first,last=p['volume'].split('–');parts.extend([('citation_firstpage',first),('citation_lastpage',last)])
    if match:
        parts.append(('citation_volume',match.group(1)))
        if match.group(2):parts.append(('citation_issue',match.group(2)))
        pages=match.group(3).split('–')
        parts.append(('citation_firstpage',pages[0]))
        if len(pages)==2:parts.append(('citation_lastpage',pages[1]))
    return ''.join(f'<meta name="{E(k)}" content="{E(v,quote=True)}">\n' for k,v in parts)
def structured(p):
    s={'@context':'https://schema.org','@type':'Chapter' if p['kind']=='chapter' else 'ScholarlyArticle','headline':p['title'],'name':p['title'],'author':[{'@type':'Person','name':a,**({'sameAs':[ORCID,WHU,EN,SCHOLAR]} if a=='Ran Tao' else {})} for a in p['authors']],'datePublished':p['year'],'description':p['summary'],'keywords':p['keywords'],'inLanguage':p['language'],'url':canonical(paperpath(p)),'isPartOf':{'@type':'Book' if p['kind']=='chapter' else 'Periodical','name':p['journal']}}
    if p['abstract']:s['abstract']=p['abstract']
    if p['doi']:s['identifier']=p['doi'];s['sameAs']=doi(p)
    if p['localpdf']:s['encoding']={'@type':'MediaObject','contentUrl':SITE+p['localpdf'],'encodingFormat':'application/pdf'}
    return s
def pubrow(p,current,full=False):
    return f'''<article class="pub" data-publication data-theme="{E(p['theme'])}" data-search="{E(p['abstract'],quote=True)}"><div class="year">{p['year']}</div><div><h3>{link(p['title'],paperpath(p),current)}</h3><p class="meta">{E(', '.join(p['authors']))} · <i>{E(p['journal'])}</i>{' · '+E(p['volume']) if p['volume'] else ''}</p><p class="desc">{E(p['summary'])}</p><div class="links">{link('Paper details',paperpath(p),current)} {link('DOI',doi(p),current) if p['doi'] else ''} {filelink(p,current)} {link('Code',GH+'/'+p['repo'],current) if p['repo'] else ''}</div>{'<p class="small">'+E(' · '.join(p['keywords']))+'</p>' if full else ''}</div></article>'''
def tile(title,desc,path,current,label='Explore'):
    return f'<article class="tile"><div class="theme-line"></div><h3>{link(title,path,current)}</h3><p>{E(desc)}</p>{link(label,path,current,"tag")}</article>'
def methodtile(m,current):
    return tile(m['name'],m['question'],methodpath(m),current,'Method guide')
def section(title,content,current=None,more=None,alt=False):
    return f'<section class="section{" alt" if alt else ""}"><div class="wrap"><div class="section-heading"><h2>{E(title)}</h2>{link(more[0],more[1],current) if more else ""}</div>{content}</div></section>'
def pagehead(title,lead,body):
    return f'<div class="wrap page"><h1>{E(title)}</h1><p class="lead">{E(lead)}</p>{body}</div>'
pages={}
def write(path,title,desc,body,extra='',ld=None):
    pages[path]=(title,desc,body)
    current=path
    nav=''.join(f'<a href="{E(href(p,current))}"'+(' aria-current="page"' if (p==current or (current.startswith('papers/') and label=='Publications') or (current.startswith('methods/') and label=='Methods')) else '')+f'>{label}</a>' for label,p in NAV)
    ldtag=f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False).replace("</","<\\/")}</script>' if ld else ''
    footer=f'<footer class="footer"><div class="wrap"><div><strong>GIS Flow Lab</strong><p>School of Remote Sensing and Information Engineering<br>Wuhan University · Wuhan, China</p><p class="muted">Research website of Prof. Ran Tao</p></div><div><p>{link("WHU faculty profile",WHU,current)}{link("English profile",EN,current)}{link("Google Scholar",SCHOLAR,current)}{link("GitHub",GH,current)}{link("ORCID",ORCID,current)}</p><p>{link("rantao@whu.edu.cn","mailto:rantao@whu.edu.cn",current)}</p></div></div></footer>'
    html=f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)} | GIS Flow Lab</title><meta name="description" content="{E(desc,quote=True)}"><meta name="robots" content="index,follow"><link rel="canonical" href="{canonical(path)}"><meta property="og:title" content="{E(title,quote=True)}"><meta property="og:description" content="{E(desc,quote=True)}"><meta property="og:url" content="{canonical(path)}"><link rel="stylesheet" href="{href('assets/site.css',current)}"><script defer src="{href('assets/site.js',current)}"></script>{extra}{ldtag}</head>
<body><a class="skip" href="#main">Skip to content</a><header><div class="wrap head"><a class="brand" href="{href('index.html',current)}"><span class="mark" aria-hidden="true">GF</span>GIS Flow Lab</a><nav aria-label="Main navigation">{nav}</nav></div></header><main id="main">{body}</main>{footer}</body></html>'''
    f=ROOT/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(html)
# Home
cur='index.html'
hero=f'''<section class="hero"><div class="wrap hero-layout"><div class="hero-copy"><p class="eyebrow">GIScience · Wuhan University</p><h1>Geography<br><em>in motion.</em></h1><p>Developing spatial statistics and geospatial AI to understand the patterns, relationships and dynamics of our interconnected world.</p><div class="actions">{link('Explore our research','research/index.html',cur,'button')} {link('Browse publications','publications/index.html',cur,'button outline')}</div></div><figure class="flow-figure"><canvas class="flow-art" width="780" height="510" role="img" aria-label="Illustration of curved geographic flow connections between multiple clusters of locations."><span>Illustrative spatial flows connecting locations in an interconnected network.</span></canvas><figcaption>Geographic flow networks <span>Conceptual illustration</span></figcaption></figure></div></section>'''
themes=''.join(tile(title,desc,'research/index.html#'+slug,cur,'Research area') for title,desc,slug in THEMES.values())
home=hero+section('Research areas','<div class="grid">'+themes+'</div>',cur,('All research','research/index.html'))
home+=section('Recent publications','<div class="pub-list">'+''.join(pubrow(p,cur) for p in [BY['conditional-flowlisa'],BY['gwcca'],BY['ev-charging'],BY['bit']])+'</div>',cur,('All publications','publications/index.html'),True)
home+=section('Methods library','<div class="grid three">'+''.join(methodtile(next(m for m in M if m['slug']==s),cur) for s in ['ggpr','bit','conditional-flowlisa','gwcca','flowlisa','flow-clustering'])+'</div>',cur,('All methods','methods/index.html'))
home+=section('Work with us',f'<p class="lead">We welcome researchers interested in geographic information science, spatial statistics, human mobility and GeoAI. Learn more about the group and opportunities for collaboration.</p><div class="actions">{link("Meet the lab","people/index.html",cur,"button")} {link("Contact Prof. Tao","mailto:rantao@whu.edu.cn",cur,"button outline")}</div>',alt=True)
write(cur,'Spatial statistics, geographic flows and GeoAI','GIS Flow Lab at Wuhan University develops spatial statistics, geographic flow analytics and GeoAI methods.',home,ld={'@context':'https://schema.org','@type':'ResearchOrganization','name':'GIS Flow Lab','url':SITE,'parentOrganization':{'@type':'CollegeOrUniversity','name':'Wuhan University'},'member':{'@type':'Person','name':'Ran Tao','sameAs':[WHU,EN,GH,SCHOLAR,ORCID]}})
# Research
cur='research/index.html'
research=''
for theme,(title,desc,slug) in THEMES.items():
    plist=[p for p in P if p['theme']==theme]
    research+=f'<section id="{slug}" class="section"><div class="section-heading"><h2>{E(title)}</h2></div><p class="lead">{E(desc)}</p><div class="pub-list">'+''.join(pubrow(p,cur) for p in plist)+'</div></section>'
write(cur,'Research','Research in geographic flows, spatial statistics, GeoAI and human dynamics.',pagehead('Research','We build geographic methods and apply them to complex problems in movement, cities, transport and health.',research))
# Publications
cur='publications/index.html'
controls='<div class="filter"><div class="field"><label for="publication-search">Search publications</label><input id="publication-search" type="search" placeholder="Title, author, method or keyword"></div><div class="field"><label for="theme-filter">Research area</label><select id="theme-filter"><option value="">All research areas</option>'+''.join(f'<option>{E(t)}</option>' for t in THEMES)+'</select></div><button id="reset-filter" class="button outline" type="button">Clear filters</button></div>'
pubbody=controls+f'<p id="publication-count" class="count" aria-live="polite">{len(P)} publications</p><div class="pub-list">'+''.join(pubrow(p,cur,True) for p in P)+'</div><p id="empty-results" hidden class="empty">No publications match your search.</p><p class="small">This collection includes publications supplied by the author and the WHU research catalog. '+link('Complete scholarly profile',SCHOLAR,cur)+' · '+link('WHU research page and attachments',WR,cur)+'</p>'
write(cur,'Publications','Search publications by author, research question, method or subject.',pagehead('Publications','Explore research articles and book chapters, with English abstracts, citation details, DOI links and available full text.',pubbody))
# individual scholarly pages
for p in P:
    cur=paperpath(p)
    related=[m for m in M if p['slug'] in m['publications']]
    cit=pubcitation(p)
    body=f'''<article class="wrap page"><div class="crumb">{link('Publications','publications/index.html',cur)} / {E(p['year'])}</div><p class="eyebrow">{E(p['theme'])}</p><h1>{E(p['title'])}</h1><p class="byline">{E(', '.join(p['authors']))}</p><p class="lead"><i>{E(p['journal'])}</i> · {E(p['year'])}{' · '+E(p['volume']) if p['volume'] else ''}</p><div class="actions">{link('Publisher / DOI',doi(p),cur,'button') if p['doi'] else ''}{link('Read PDF',p['localpdf'],cur,'button outline') if p['localpdf'] else (link('WHU research page',WR,cur,'button outline') if p['pdf'] else '')}{link('Code on GitHub',GH+'/'+p['repo'],cur,'button outline') if p['repo'] else ''}{link('Data and code (Figshare)','https://doi.org/10.6084/m9.figshare.30978898',cur,'button outline') if p['slug']=='conditional-flowlisa' else ''}</div><div class="article-grid"><div class="article-body"><h2>Research summary</h2><p>{E(p['summary'])}</p><h2>Keywords</h2><div class="chips">{''.join(f'<span class="chip">{E(k)}</span>' for k in p['keywords'])}</div>'''
    if p['abstract']:body+='<h2>Abstract</h2><p>'+E(p['abstract'])+'</p>'
    if related:body+='<h2>Related method guides</h2><div class="grid">'+''.join(methodtile(m,cur) for m in related)+'</div>'
    body+=f'''<h2>Full text</h2><p>{filelink(p,cur)}</p>'''
    if p['localpdf']:
        body+='<p class="small">PDF hosted with the article’s original notices intact. Please cite the published work.</p>'
    elif p['pdf']:
        body+=f'<p class="note">The PDF attachment is listed on the university website. If the direct link fails, open the {link("WHU research page",WR,cur)}.</p>'
    else:
        body+='<p class="small">For the chapter or article text, consult the publisher page.</p>'
    body+=f'''</div><aside class="paper-data"><h2>Citation</h2><p id="cite-{p['slug']}">{E(cit)}</p><button type="button" class="button outline" data-copy="cite-{p['slug']}">Copy citation</button>{f'<h3>Digital Object Identifier</h3><p>{link(p["doi"],doi(p),cur)}</p>' if p['doi'] else ''}{f'<h3>Institutional research profile</h3><p>{link("WHU research catalog",WR,cur)}</p>' if p["pdf"] else ""}</aside></div></article>'''
    write(cur,p['title'],p['summary'],body,meta(p),structured(p))
# Methods
cur='methods/index.html'
write(cur,'Methods library','Scientific methods for local spatial statistics, geographic flow analytics, and GeoAI.',pagehead('Methods library','Start with a scientific question. Each guide links the method to its original paper, terminology and available implementation.','<div class="grid three">'+''.join(methodtile(m,cur) for m in M)+'</div><p class="note">'+link('Choosing a method: practical guide','tutorials/index.html',cur)+'</p>'))
for m in M:
    cur=methodpath(m); refs=[BY[s] for s in m['publications']]
    body=f'''<div class="wrap page"><div class="crumb">{link('Methods library','methods/index.html',cur)} / {E(m['name'])}</div><p class="eyebrow">{E(m['subtitle'])}</p><h1>{E(m['name'])}</h1><p class="lead">{E(m['question'])}</p><div class="article-grid"><div class="article-body"><h2>Overview</h2><p>{E(m['overview'])}</p><h2>Input</h2><p>{E(m['input'])}</p><h2>Output and interpretation</h2><p>{E(m['output'])}</p><h2>Source publications</h2><div class="pub-list">{''.join(pubrow(p,cur) for p in refs)}</div></div><aside class="paper-data"><h2>Resources</h2><p>{link('Method selection guide','tutorials/index.html',cur)}</p>'''
    for p in refs:
        if p['repo']:body+=f'<p>{link(p["repo"],GH+"/"+p["repo"],cur)}</p>'
        if p['slug']=='conditional-flowlisa':body+=f'<p>{link("Figshare data and code","https://doi.org/10.6084/m9.figshare.30978898",cur)}</p>'
    if m['slug']=='flowlisa':body+=f'<p>{link("FlowLISA repository",GH+"/FlowLISA",cur)}</p>'
    body+='<p class="small">For equations, tests and validation details, refer to the source papers. These guides are concise introductions, not replacement documentation.</p></aside></div></div>'
    write(cur,m['name']+' — '+m['subtitle'],m['question'],body)
# Software
cur='software/index.html'
repohtml=''.join(f'<article class="tile"><div class="theme-line"></div><h3>{link(n,GH+"/"+n,cur)}</h3><p>{E(d)}</p><div class="links">{link("Repository",GH+"/"+n,cur)}{link("Method family","methods/flowlisa/index.html",cur) if n=="FlowLISA" else link("Related paper",paperpath(BY[s]),cur)}</div></article>' for n,d,s in REPOS)
repohtml+=tile('Conditional FlowLISA data and code','Reproducibility materials for PC-FlowLISA and FC-FlowLISA.','https://doi.org/10.6084/m9.figshare.30978898',cur,'Figshare record')
write(cur,'Software and data','Research software for spatial statistics and geographic flow analysis.',pagehead('Software & data','Browse implementations and reproducibility resources from the existing GitHub account and published research.','<div class="grid three">'+repohtml+'</div><p>'+link('View all GitHub repositories',GH+'?tab=repositories',cur)+'</p>'))
# Tutorials
cur='tutorials/index.html'
rows=[('Two local spatial variables','Local BiT','bit'),('Two sets of variables across locations','GWCCA','gwcca'),('Predict a value at a geographic location','GGPR / GeoGAT-P','ggpr'),('Detect clustering in discrete OD events','Flow K / Cross K','flow-k'),('Compare aggregated flow types or times','FlowLISA family','flowlisa'),('Adjust flow associations for confounders','PC-FlowLISA / FC-FlowLISA','conditional-flowlisa'),('Identify irregular interaction regions','flowAMOEBA / density-based flows','flow-clustering'),('Compare spatial association over time','Longitudinal LISA','longitudinal-lisa'),('Model persistent dyad heterogeneity','OD-pair fixed effects','od-fixed-effects'),('Identify spatial point-clustering scales','Incremental K-function','incremental-k'),('Speed up large weighted-flow analyses','Intelligent Flow Data Reduction','flow-data-reduction')]
tutorial='<h2>Choosing an analytical method</h2><div class="table-scroll"><table class="matrix"><thead><tr><th scope="col">Scientific question</th><th scope="col">Method to explore</th></tr></thead><tbody>'+''.join(f'<tr><td>{E(q)}</td><td>{link(name,"methods/"+slug+"/index.html",cur)}</td></tr>' for q,name,slug in rows)+'</tbody></table></div><h2>Before you implement</h2><ol class="shortlist"><li>Identify the observation unit: an area, point, individual flow event, aggregated OD dyad or time-indexed flow.</li><li>Specify what association, prediction or clustering means for your research question. Preserve both endpoints for flow analysis.</li><li>Check the assumptions, reference model, neighborhood or spatial weight definition and appropriate inference procedures in the original paper.</li><li>Use independent validation or simulation where practical, assess sensitivity, and report your implementation and parameters.</li></ol><p>'+link('Explore code and data','software/index.html',cur)+'</p>'
write(cur,'Tutorials','Choose a spatial statistical or GeoAI method based on a research question.',pagehead('Tutorials','A practical starting point for selecting methods by geographic data type and research objective.',tutorial))
# People
cur='people/index.html'
people=f'''<div class="person"><p class="eyebrow">Lab director</p><h2>Ran Tao 陶然</h2><p><strong>Professor of GIScience</strong><br>School of Remote Sensing and Information Engineering, Wuhan University</p><p>Ran Tao studies geographic flow analysis, spatial statistics, GeoAI and human mobility. Before joining Wuhan University in 2025, he was an associate professor at the University of South Florida. He received his Ph.D. in Geography and Urban Regional Analysis from the University of North Carolina at Charlotte in 2017.</p><div class="links">{link('WHU profile',WHU,cur)} {link('English academic profile',EN,cur)} {link('Google Scholar',SCHOLAR,cur)} {link('ORCID',ORCID,cur)} {link('GitHub',GH,cur)}</div><p>{link('rantao@whu.edu.cn','mailto:rantao@whu.edu.cn',cur)}</p></div><h2 style="margin-top:36px">Join the lab</h2><p class="lead">The group welcomes inquiries from prospective postdoctoral researchers, graduate students and undergraduates with an interest in geographic information science and related research.</p><p>{link('Contact Prof. Tao','mailto:rantao@whu.edu.cn',cur,'button')}</p>'''
write(cur,'People','Lab director Ran Tao and research opportunities at Wuhan University.',pagehead('People','Research group at the School of Remote Sensing and Information Engineering, Wuhan University.',people),ld={'@context':'https://schema.org','@type':'Person','name':'Ran Tao','jobTitle':'Professor','affiliation':{'@type':'CollegeOrUniversity','name':'Wuhan University'},'sameAs':[WHU,EN,GH,SCHOLAR,ORCID],'email':'rantao@whu.edu.cn'})
# crawler files
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+SITE+'sitemap.xml\n')
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{canonical(p)}</loc></url>\n' for p in pages)+'</urlset>\n')
(ROOT/'llms.txt').write_text('# GIS Flow Lab\n\n> Geographic flow analysis, spatial statistics and GeoAI, led by Ran Tao at Wuhan University.\n\n## Core resources\n'+''.join(f'- [{n}]({canonical(p)})\n' for n,p in NAV)+'\n## Scientific methods\n'+''.join(f'- [{m["name"]}]({canonical(methodpath(m))}): {m["question"]}\n' for m in M)+'\n## Publications\n'+''.join(f'- [{p["title"]}]({canonical(paperpath(p))}) ({p["year"]}). {p["summary"]}\n' for p in P)+'\n## Official profiles\n- [WHU faculty profile]('+WHU+')\n- [Google Scholar]('+SCHOLAR+')\n- [GitHub]('+GH+')\n')
(ROOT/'.nojekyll').touch()
# Single HTML review copy: links to every internal page are rewritten to anchors.
def anchor(path):return 'view-'+path.replace('/index.html','').replace('/','-').replace('index.html','home')
def rewrite(body,path):
    def sub(match):
        h=match.group(1)
        if h.startswith(('http:','https:','mailto:','#')):return match.group(0)
        target,sep,frag=h.partition('#')
        resolved=posixpath.normpath(posixpath.join(posixpath.dirname(path),target))
        if resolved in pages:return 'href="#'+(frag if sep else anchor(resolved))+'"'
        if resolved.startswith('papers/files/'):
            slug=Path(resolved).stem
            paper=BY.get(slug)
            if paper and paper['doi']:return 'href="'+doi(paper)+'"'
        return match.group(0)
    return re.sub(r'href="([^"]+)"',sub,body)
preview=ROOT.parent/'GIS_Flow_Lab_preview.html'
nav=''.join(f'<a href="#{anchor(p)}">{n}</a>' for n,p in NAV)
# Keep all publication pages in DOM but search on catalog only.
parts=[]
for p,(title,desc,body) in pages.items():
    b=rewrite(body,p)
    if p!='publications/index.html':b=b.replace('data-publication','data-preview-publication')
    parts.append(f'<section id="{anchor(p)}" class="preview-part">{b}</section>')
css=(ROOT/'assets/site.css').read_text()+'.preview-part{scroll-margin-top:115px;border-bottom:1px solid #dbe5e9}.preview-part [id]{scroll-margin-top:115px}.preview-note{background:#edf6f4;padding:10px 0;font-size:14px;color:#325361}.preview-part:not(#view-home) .page{min-height:0}'
preview.write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GIS Flow Lab — review copy</title><style>{css}</style></head><body><header><div class="wrap head"><a class="brand" href="#view-home"><span class="mark">GF</span>GIS Flow Lab</a><nav>{nav}</nav></div></header><div class="preview-note"><div class="wrap">Offline review copy — each paper and method has its own permanent URL in the GitHub Pages version. PDF links in this preview open publisher pages or WHU attachments; direct PDF files are included in the site package.</div></div><main>' + ''.join(parts) + '</main><footer class="footer"><div class="wrap"><strong>GIS Flow Lab · Wuhan University</strong><div><a href="'+WHU+'">WHU profile</a><a href="'+EN+'">English profile</a><a href="'+GH+'">GitHub</a></div></div></footer><script>'+(ROOT/'assets/site.js').read_text()+'</script></body></html>')
print(f"Generated {len(pages)} pages, {len(P)} publications, {len(M)} method guides and {len(REPOS)} GitHub repository links.")

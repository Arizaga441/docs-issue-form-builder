"""Compile a narrow explicit support guide into a locally checked Issue Form."""
from pathlib import Path
import argparse,json,re
from bs4 import BeautifulSoup
import yaml
from capture import load_pages,one_text,output_dir,dump,capture_one
ROOT=Path(__file__).parent

def validate(form):
    if not isinstance(form,dict) or set(form)!={'name','description','body'}:raise ValueError('unsupported form envelope')
    for key,limit in [('name',64),('description',140)]:
        if not isinstance(form[key],str) or not form[key].strip() or not 1<=len(form[key])<=limit or any(ord(c)<32 for c in form[key]):raise ValueError('invalid form metadata')
    fields=form['body']
    if not isinstance(fields,list) or not 1<=len(fields)<=20:raise ValueError('use 1 to 20 fields')
    seen=set()
    for field in fields:
        if not isinstance(field,dict) or set(field)!={'type','id','attributes','validations'}:raise ValueError('unsupported field shape')
        kind=field['type'];key=field['id']
        if kind not in {'input','textarea','dropdown'} or not isinstance(key,str) or not re.fullmatch(r'[a-z][a-z0-9_-]{0,39}',key) or key in seen:raise ValueError('unsupported field type or duplicate/invalid ID')
        seen.add(key);attrs=field['attributes']
        if not isinstance(attrs,dict) or set(attrs)!=({'label','description','options'} if kind=='dropdown' else {'label','description'}):raise ValueError('unsupported attributes')
        for name in ['label','description']:
            if not isinstance(attrs[name],str) or not attrs[name].strip() or not 1<=len(attrs[name])<=300:raise ValueError('missing or oversized field text')
        if not isinstance(field['validations'],dict) or field['validations'].keys()!={'required'} or type(field['validations']['required']) is not bool:raise ValueError('required must be boolean')
        if kind=='dropdown':
            options=attrs['options']
            if not isinstance(options,list) or not 2<=len(options)<=10 or any(not isinstance(x,str) or not x.strip() or not 1<=len(x)<=100 for x in options) or len(set(options))!=len(options):raise ValueError('invalid options')
    return form

def compile_guide(html,url,sha):
    soup=BeautifulSoup(html,'html.parser');mains=soup.select('main[data-form-name]')
    if len(mains)!=1:raise ValueError('exactly one marked support guide required')
    main=mains[0];fields=[];sources=[]
    for index,section in enumerate(main.select('section[data-field-id]'),1):
        kind=section.get('data-field-type');required=section.get('data-required')
        if required not in {'true','false'}:raise ValueError('required state must be explicit')
        attrs={'label':one_text(section,'[data-label]'),'description':one_text(section,'[data-description]')}
        options=section.select('[data-option]')
        if kind=='dropdown':attrs['options']=[n.get_text(' ',strip=True) for n in options]
        elif options:raise ValueError('only dropdown fields accept option lists')
        field={'type':kind,'id':section.get('data-field-id'),'attributes':attrs,'validations':{'required':required=='true'}}
        fields.append(field);sources.append({'id':field['id'],'source_section':index,'source_url':url,'source_html_sha256':sha})
    form={'name':main.get('data-form-name'),'description':main.get('data-form-description'),'body':fields}
    return validate(form),sources

def run(manifest,out):
    origin,pages,withheld=load_pages(manifest)
    if len(pages)!=1 or withheld:raise ValueError('one complete accepted support guide required')
    p=pages[0];form,sources=compile_guide(p['html'],p['url'],p['sha256'])
    text=yaml.safe_dump(form,sort_keys=False,allow_unicode=True)
    restored=yaml.safe_load(text);validate(restored)
    if restored!=form:raise ValueError('YAML round trip changed the form')
    report={'origin':origin,'status':'pass','summary':{'fields':len(form['body']),'required':sum(f['validations']['required'] for f in form['body']),'dropdowns':sum(f['type']=='dropdown' for f in form['body'])},'yaml_round_trip':True,'github_rendering_verified':False,'scope':'local syntax and supported-subset checks; server acceptance unverified'}
    out=output_dir(out);(out/'bug_report.yml').write_text(text,encoding='utf-8');dump(out/'field-sources.json',sources);dump(out/'report.json',report)
    (out/'report.md').write_text('# Issue Form build\n\n'+json.dumps(report['summary'],sort_keys=True)+'\n\nYAML round trip and local supported-subset checks passed. Actual GitHub rendering was not tested. The example is not enabled automatically.\n');return report

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='command',required=True)
    for cmd in ['demo','build']:
        q=s.add_parser(cmd);q.add_argument('--manifest',default=str(ROOT/'fixtures/manifest.json'));q.add_argument('--out',required=True)
    q=s.add_parser('collect');q.add_argument('--url',required=True);q.add_argument('--out',required=True);a=p.parse_args()
    if a.command=='collect':r=capture_one(a.url,a.out);print(r['status']);return 0 if r['status']=='accepted-observation' else 2
    try:r=run(a.manifest,a.out)
    except (ValueError,OSError,yaml.YAMLError):p.exit(1,'Support guide or generated form rejected.\n')
    print(json.dumps(r['summary'],sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())

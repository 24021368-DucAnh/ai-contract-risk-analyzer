import pytest

from scripts import audit_risk_evidence as audit


@pytest.mark.parametrize('key',['C02','D02'])
@pytest.mark.parametrize('bad',['unknown','type','blank','negative','selector'])
def test_facts(key,bad):
    r,g=audit.read_vignettes()
    assert len(r)==88
    audit.verify_vignettes(r,g)
    row=next(y for y in r if y['case_id']==f'N2P0-{key}-HN')
    f=row['synthetic_facts']
    if bad=='unknown':row['synthetic_facts']={'unknown':False}
    if bad=='type':f[next(k for k in f if type(f[k]) is int)]=True
    if bad=='negative':f[next(k for k in f if type(f[k]) is int)]=-1
    if bad=='blank':f[next(iter(f))]='\ufe0f'*50
    if bad=='selector':row['scenario']='\ufe0f'*50
    with pytest.raises(ValueError):audit.verify_vignettes(r,g)

@pytest.mark.parametrize('kind',['zero', 'control', 'duplicate', 'repeated', 'unknown', 'promotion'])
def test_vignettes(kind):
    r,g=audit.read_vignettes()
    if kind=='zero':r[0]['scenario']='\u200b'
    if kind=='control':r[0]['scenario']+='x\u0001'
    if kind=='duplicate':r[0]['scenario']=r[1]['scenario']
    if kind=='repeated':g[0]['questions']*=2
    if kind=='unknown':r[0]['runtime_admission']=True
    if kind=='promotion':r[0]['gold_label']='P'
    with pytest.raises(ValueError):audit.verify_vignettes(r,g)

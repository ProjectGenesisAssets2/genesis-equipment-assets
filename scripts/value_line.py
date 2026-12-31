"""Compare the observable 200 BB limp / raise / call line, never as a training label."""
import hashlib, re, csv, io, json
from collections import defaultdict, Counter
from zipfile import ZipFile
from scipy.stats import t
from statistics import mean, stdev
from math import sqrt

def stats(records):
    return dict(n=len(records),net=sum(records),increment_vs_fold=sum(records)+len(records),
                mean_vs_fold=mean(records)+1 if records else None,
                large=sum(y<=-30 for y in records),stacks=sum(y==-200 for y in records))

def interval(x):
    d=t.ppf(.975,len(x)-1)*stdev(x)/sqrt(len(x))
    return [mean(x),mean(x)-d,mean(x)+d]

out={}
def cells():return defaultdict(list)
samples={s:cells() for s in ['train','dev','down']}
def hand(r1,r2,suited):
    a,b=sorted([r1,r2],reverse=True)
    return '23456789TJQKA'[a]+'23456789TJQKA'[b]+('' if a==b else 's' if suited else 'o')
sources=json.loads(ZipFile('cfit.zip').read('sources.json'))
for split in ('dev','train'):
    offers=Counter()
    calls=defaultdict(list)
    totals=defaultdict(float)
    for j in range(8):
        name=f'calls-{j}.json'
        raw=ZipFile('tr-'+name[:-5]+'.zip').read(name)
        assert hashlib.sha256(raw).hexdigest()==sources[name]
        for i,net,states in json.loads(raw):
            if (i%10000<3750)!=(split=='train'):
                continue
            totals[i//250]+=0
            for x in states:
                if x[2]==2 and x[17]==200 and x[1]==0 and x[32] and x[14]==1 and x[36]==1 and x[26]==1:
                    offers[x[13]+1]+=1
                    if x[13]==2:
                        calls['all'].append(net)
                        key=hand(round(12*x[19]),round(12*x[20]),int(x[22]))
                        samples[split][key].append((i//250,net+1))
                        regime=('pressure','stable','pressure','changing','pressure')[(i//250)%5]
                        calls[regime].append(net)
                        totals[i//250]+=.4*(net+1)
    out[split]=dict(raise_size_bb_for_paid_calls=offers,called_3bb={k:stats(v) for k,v in calls.items()},
                    incremental_bb100=interval(list(totals.values())))
for name,file in [('reference','base.zip'),('ev','ev.zip'),('downside','down.zip')]:
    z=ZipFile(file)
    sizes=Counter()
    records=[]
    totals=defaultdict(float)
    parts=defaultdict(list)
    for r in csv.DictReader(io.TextIOWrapper(z.open(next(f for f in z.namelist() if f.endswith('hands.csv'))))):
        session=int(r['session'])
        totals[session]+=0
        if int(r['seat'])!=1: continue
        m=re.match(r'cb(\d+)([cfb])',r['action'])
        if not m: continue
        sizes[int(m.group(1))/100]+=1
        if m.groups()!=('300','c'):continue
        value=float(r['net_bb'])
        totals[session]+=value+1
        records.append(value)
        if r['action'].endswith('f'):
            phase=r['action'].split('/')[-1]
            last=(len(re.findall(r'b\d+|[cfk]',phase))-1)%2
            k=('fold_hero' if last else 'fold_rival')+'_'+str(r['action'].count('/'))
        else:k='showdown'
        parts[k].append(value)
    out[name]=dict(raise_size_bb=sizes,called_3bb=stats(records),
                   incremental_bb100=interval(list(totals.values())),
                   paths={k:stats(v) for k,v in parts.items()})

# All completed sessions indexed by GitHub's artifact SHA-256.
artifacts={98:'381955b27cffffc7e30431a033e4f632aa8fe694ecfb0dd9aaba38d1119eec08',96:'28f903fb8fbf5d7ce96778bc6e50feddcdd086116266ac68f1e232ddbcf5763a',99:'317b9e2fb25814753855d3918460cc8568a233445c43126ee1cd8f5e80f7ca2e',97:'2b92d3c3a5c42f533647bf6dee5fb031e5fe6427622e3b6e06978cc23c01ddb0',94:'a2d626c3f6da88359e3b5377ebd39c35adc565f8dbae22c75c7cf432eed6cf4c',93:'5da6fec49db118ef1068c50eb6efd56d9ee337bc677f1502a98aedf07c07e422',92:'2f3cc71ffaec2c6ce6757930c06a42949f123f84c62ec0b9304aede815fb0da3',91:'da8cd4df04e14297efcacb7907980a6eb3603552a8b373dc5af9e053cb6d0428',90:'52c5b6e6c03ce1a4a661db34b2da04ec5e337ea1868efe6b1ba09cf0b0ed91c2',89:'45d240b62ec8f048cff325f70bed72d5fcb584541c4e7689af1a9aa6ef76bfd8',88:'cbbe52d8a4ad17913d4c78247aac435684b9d8c587fed60e1deece7206f5f18d',87:'1905ee519a7a302986daf0b0b2ca111886ef6f68368125695173289357cebcd2',86:'48a8619fedde4f48f8f27fba24106757c09b957771722335a0a1609ab5b2234f',84:'13c8cc95a731dec4ba67cf324580b401a8921cc837e23eb3b74541f9d33e97b4',85:'f38377fc46f483f5a3949bcb07df0fd83bbe7192521938c3b7a7015879ba438d',82:'c7cdd71078d5ae8fd93e5e667975c6fbab6d3d9cc93779c03ec9473a5d4d3f18',81:'0d04e6c328d3f8ad183f243a691043011ba6d881e50cc875b0e3ed8dba23298f',83:'a8593f4fb1a3e7d136c15255f5a9fa7fd8ed3c5f3e09b82df52bcf44a6f37d3d',80:'2ae5692bbb2282777bd123c7cfea86207e7a4f6ac891b91ebdaec0214e895817',78:'5885b938868119c799c41b2eeb2856984422fb7357fbad8c18e36c3b2ceb90e4',76:'6d64cbab296d546dd059b374909d69daa84bd3d15f5b9c935195eb404000631d',79:'20120dde931aa75d5c4d624c0998853564cb602afbb6b6b5d1c0740fde5dae77',77:'900ff1711842fdeae60721b941e6e488ebe23c6640fd678461cd6697fc70a180',74:'6d710e95d34a3ab077b33b76117fd8146010911403794f1e031d44aab25006c6',75:'dd46553637bab882c7cfc9f0dcc34074eca90bb1963779823871297c4f1c4dab',73:'f3c1cbd018e680e084e7eec811211bd6f1775afa391303104a5cc80d4a32048b',71:'02556cc335f260ad5dede641cf81bb9a1024aa650082eea33019a40f10423dca',72:'bce0c15886e7fea4fe99d1a5165e32d106a3825e64ff2a432d38adf33fdeb4de',70:'165886d75c5abdbe29620505a61b523e33720721fe49f163a39283c8b5a587b5',68:'b98d33398d514b2637ff4dfb412e54bde89a858da4adbe30413bbf11ec3a441c',67:'e3e71ad9a1ca73ecc7e71f89c34f6dbf0272eb05c00667e682d2018e05973a06',69:'94028fc826da67d413404f5b758f4839a22bc3f9e1fdab0715ecbb24f05231d1',66:'a6ffbaf927be7ca80e87bced79cc4e8e1895da08fe9ef7306ae5118cffb49175',65:'7aa9bb270b59923f1280b753c17a21ae3503f5d9e012ad74bc54a45f0c68bbf9',64:'a9922ef758815d8f0acf8bf6c4109e7ba619c0449e914573d0333f0d6c12133b',63:'cdcc706683d63a41886e776c56021084a4268bc6a1f63adebe286939fbeab8aa',62:'643983bf1273eaee8b04c21630b1fa918c7390596c879381c68e6c388c4dab27',61:'844a43a036a6cfda0b535d20340912b925b32c765136c7b1abfbc176e43736f7',58:'8982e782195dd430bda62842430b4c304f9a501d1daaf9c3fad00494bc66fa4f',60:'750c8561a23acc52c0ceb356f88e72990b6c432cbdd687bf13552e9ece6a79e4',59:'138cf3719f20f99620b6f83f5730319b6c603988d63f0388dd1b386ec168beac',57:'482b4f5a5f9ba7d0d07a1b081e886f647d3add73d024d5f90328fdf867c0c502',55:'efc83821862e1af4b9e1a7369dd4c3bb01a5cd812ed431be5317e520f6bd8df5',56:'2f4055773ce6c307013397936acf1ddfed4501da3e6cf7bc26797bcc5771863b',54:'32cb26cd328af08fee72cb09e4456cdb22010c762bda47967478c46621c0f661',52:'53dcdd18dda37259833a18e20251cbf4b58abc9697899b920f5dab0f8a18f461',51:'42248713b622efd43a1ebda77c0e7ed4e8fdd9ba5beaccc82dae6676682e21d0',53:'834f597f087d2c986f2b171b5270510f79b0497148394742cd9c717e6fe7391c',50:'031792d395484971b3d2ad929efe917f204249b649a0db97056d5f34edf1d18e',48:'517b640f19accc8056452e137ceac2093c7ba41c2dd4221881f62f3522563639',49:'5945ec600cd02d5e5d4d4eae4452c4af95bcd7ac36019e10a2675dfb038caa24',47:'3ef79851af49e109135937f1ecc6789fb908b1aa825cc4949d5e2c9e0f45e66a',46:'7ab09fcd4b6601e13b718a2cc80bb7d72346fdb52812693937fd7c1dc7543aae',45:'ac5afb7b31beac0596b1167ee36e0148b4fda277779526817ce84cb7728a56ff',44:'cbe10954b48e4277eaef50e26c86ceb278889b8737b0d405bb33cf0c0f5ef377',41:'5200585f974202fd98379e93019abde390c8d6612b07209a1a4a5a1b2b0b1c9e',42:'efe7312eb55ff83292476d81e0294ca545cc62df26ad972697b7f7859bc2b9bb',43:'c8b7c52fb4383ffba103167d26872c63064e6015d25c19916c773b3d2f6b239a',39:'41e56b5ed4b4282177852a38add76a8c8ef312789957afcabdf9a7a57613878f',38:'93af936ce40b6ce741382e8f002b838dbfb7d31fbdfd37daae66da99f0375ee4',37:'9d13fe92e638233573d7a9866fc61d7ba35291280e92481f16ba9342fbc99955',40:'25d15e991a69cf8ae18639c65f33b753b275ca3e1aa74c117bd5548694d3d825',36:'62a6f4f5c718156b938697d2eb68d80d2f6b6c11570b88fb52689f567ddaf795',35:'7c30aa20bab980fe851215496286271575772f17742543ff4b1884e1663187d5',34:'0bc0d2860ad63675a6a074db2f8a83bbd501b3db2348617eb4772c5588bf21e4',32:'bd3135a3997fd0aeb47bd0242c0a3e0b60f962ea933bd26fe232050d2a4c0ea9',33:'b9fdd4d17c7f65f8fb31244a0ba4f0f0136645542c20441845b8dc5f0df0226b',31:'622f0244769e9991d127736a04b53287b2b74cc86ebd5a2ac58f2db4a4bd6bd2',29:'efee79c7407847ef2fdeec96d2f6b954ef354082e8209e081d3b57161d78978b',30:'d9db42470488cc248750e5ce584a7a9e7fb903dea87ae8d8f6259d2e9e5ebdf9',28:'81a4d330fcadfa6cb0712fc106c2d91197c853ac791e804f01b4525c85f16b1b',26:'58b3ec1f8c91e89c8ac1913df9a674a9389b6fd3a9d0196a56696330bc9d58d0',27:'a2f29e4ccd4398fbbc178e6e615863fc69ab9e326f38394ddd6b7a27d72915f5',23:'b000c9b48dea8d64f76b37b29b9f9240b4ad71a0d4e450848c475c89c3a6825b',25:'3fcfd6ec72f14035da2fb48a5fefd741045e25b12978baf5327b6df0cb9fa061',24:'968438c0d02f626d914e4ec11632ed9e5892b47d7b163c0ee12d5ab695e76a6e',22:'01131230bb94ce1c8a21ab8886c7fa10c356e42e701b84c2209657ce4a087948',21:'19975a363fc525e4f3cb66091a670d21d3c07768046b71c0b42982f7f1ef8187',20:'0c5c21065360cdc358fcce58f049f2da8768b6250c751ef1f344b3ea560bd970',18:'44cf2e456e4e9c42c64dac58e664bd9bbe27088e2915f877703a436bac7b55aa',19:'80e80c6e3d02cfcceb933556a63b9b2e51d30a55322490d298f950cf9fefdc63',16:'431876d89522f3d95ecc9ae79d85c50b240b40011ec593dce4ab688c2b90da8b',17:'2a7c17c1bd5bb3358ceda083e0cfb8ffcdff86e1db7238ba74153483c573120c',15:'01d0ee95950cda8c7fdf926c5ef1034e07915cbeddc4f4071e2aca081a9afb16',14:'4f5848eec7f40774a7acecea1a6c856a217c40dfcb93a73ced14e8a471424cf2',12:'38f00e3ba369e76d3cc3381b800cc5eef6f4b7a14f42da00fe9848aa4ad603ad',11:'084021471fa2a0ab17f6d26af82423d12489d7490aec317916d3a806f107a7cf',13:'9e3bc472c0f12249571983c385d16a09b294495ac4e35ffcf6fce753b8719b95',10:'45e174a278f6572f670a7a2525fcff0a986f4f5f4117dcd782f876b80348bf35',9:'693f34ac3890cad58fbd6ba47e2612b26de6143c741783c1c10761417e750a8e',8:'6853055112c0a3c57f7a1263bd15356ac0173260b9a24db1d48494fa72e198bc',7:'dd86bdea76053bd07d8974b338de3326e2ac63377becb11c4753c8dbfc799b67',6:'efee875c31ae05d457eb4107892761cef2009b1e9ffb8bbcdc9cf0ed2bdd9aa2',4:'3424afcb4aeba6c957615b4bab685425dc46d58d1334a9e14aa610c133cab019',5:'879680187fdbff3a074ba0ea62a4e7bd2da6fbb74d634c612cf38cc7cf40d128',3:'5815ab26d5d8c1b6fd36086ae70fb5315939b4f73c5640ce482ae1276b4ff708',2:'3d1df5a7618aa5db61577190db27d5e41014be4005c3cc678fbd45bebffe7c4a',1:'51fbd27e33f4815165fc402b2931a814326547ce358c5471fa9615dd69ee7697',0:'64609448f87305b7b9aa77a4da5fae8fccf639f89b46e416527cc9d410f2af4a'}
assert set(artifacts)==set(range(100))-{95}
for session,sha in artifacts.items():
    path='dd'+str(session)+'.zip'
    with open(path,'rb') as f:assert hashlib.sha256(f.read()).hexdigest()==sha
    data=json.loads(ZipFile(path).read('slumbot-ev.json'))
    assert data['batch']==session and data['verified'] and data['version']=='downside'
    for h in data['hands']:
        if h['seat']!=1 or not h['action'].startswith('cb300c'):continue
        a,b=h['decisions'][0]['view']['hole_cards']
        key=hand('23456789TJQKA'.index(a[0]),'23456789TJQKA'.index(b[0]),a[1]==b[1])
        samples['down'][key].append((session,h['bb']+1))
assert sum(map(len,samples['down'].values()))==1537
assert sum(v for group in samples['down'].values() for _,v in group)==-1898
out['overlap']={}
for src in ['train','dev']:
    a,b=samples[src],samples['down']
    # Fixed overlap weights. Aggregate class means, never one-to-one claims.
    shared=sorted(a.keys()&b.keys())
    w={k:len(a[k])*len(b[k])/(len(a[k])+len(b[k])) for k in shared}
    result=dict(classes=len(shared))
    for label,g in [(src,a),('down',b)]:
        cnt=sum(len(g[k]) for k in shared)
        vals={k:mean(v for _,v in g[k]) for k in shared}
        clip={k:mean(min(20,max(-20,v)) for _,v in g[k]) for k in shared}
        result[label]=dict(covered=cnt,total=sum(map(len,g.values())),
              standardized_bb_per_call=sum(w[k]*vals[k] for k in shared)/sum(w.values()),
              clipped20=sum(w[k]*clip[k] for k in shared)/sum(w.values()))
    out['overlap'][src]=result
print(json.dumps(out,indent=2))

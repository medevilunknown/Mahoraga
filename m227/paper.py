from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
c=canvas.Canvas('Mahoraga-226.pdf',pagesize=(595,842))
c.setTitle('Mahoraga 226 | Rollback and defensive evaluation');c.setAuthor('Rohit Kumar Gond')
def txt(x,y,s,size=11,font='Helvetica',color='#171815'):
 c.setFillColor(color);c.setFont(font,size);c.drawString(x,842-y,s)
def para(y,s):
 for l in simpleSplit(s,'Helvetica',11,507):
  txt(44,y,l);y+=15
 return y
def header(n,title):
 c.setFillColor('#131412');c.rect(0,708,595,134,fill=1,stroke=0)
 c.drawImage('wheel-gold.png',473,729,84,84,mask='auto',preserveAspectRatio=True)
 txt(44,42,'MAHORAGA    /    STUDY 226      +      PRIVATE',10,'Helvetica-Bold','#e6bb68')
 txt(44,85,title,26,'Times-Roman','white')
 txt(44,111,'Rohit Kumar Gond    /    02 January 2027',10,'Helvetica','white')
 txt(44,812,'ELASTIC LANGUAGE MODELS    /    RESEARCH NOTE',8,'Helvetica-Bold','#755015');txt(515,812,str(n)+' / 2',9)
def h(y,s):txt(44,y,s,15,'Helvetica-Bold','#815913')
header(1,'A public forensic time check')
para(165,'Could the existing language model answer a time question from a Hack The Box investigation? We used public timestamp metadata from the official Cyber Apocalypse 2026 write-up for Deception Strategy. This was an offline replay. There was no live lab or platform score.')
h(268,'The native model failed the conversion')
para(300,'The question supplied a UTC time and asked for Unix seconds. The tokenizer mapped 23 of 24 input tokens to unknown. Its output vocabulary cannot spell digits. None of the six checkpoint and width combinations returned the correct timestamp.')
for i,(label,n,caption) in enumerate([('Native decoder',0,'0 / 6'),('Mapped recall',538/576,'538 / 576')]):
 y=405+i*46;txt(44,y,label,11)
 c.setFillColor('#e7e6e3');c.rect(165,842-y-3,285,14,fill=1,stroke=0)
 c.setFillColor('#b58a38');c.rect(165,842-y-3,285*n,14,fill=1,stroke=0);txt(476,y,caption,10,'Helvetica-Bold')
para(506,'The second row measures a different task. Python sorted four public event timestamps. A helper converted the order into familiar earlier and later facts. The decoder recalled the resulting IDs across 24 permutations. Sorting already supplied the answer.')
h(611,'What the new adapter fixed')
para(644,'A local helper returned the published conversion. After a negation failure, a gate limited input to five request forms. The helper passed 240 generated conversions, 240 rejection probes and the earlier failure case. The language core itself still lacks numeric output.')
txt(44,765,'Source   /   Hack The Box, Cyber Apocalypse 2026, Deception Strategy. Link and source ID in README.',9)
c.showPage()
header(2,'When should a strategy roll back?')
para(165,'On a separate synthetic test, the controller could retain the adaptive strategy, fall back to the previous ranker, or pause. A simulated grader scored both strategies four tasks later. Each strategy used the same three reference checks.')
h(253,'Final test   /   1,920 decisions per condition')
for i,row in enumerate([['Change rate','Strategy','Correct','Wrong','Held'],['Every 32 tasks','Always adaptive','917','234','769'],['','Global guard','737','74','1,109'],['','Local guard','754','92','1,074'],['Every 4 tasks','Always adaptive','921','212','787'],['','Global guard','584','161','1,175'],['','Local guard','759','150','1,011']]):
 for x,s in zip([44,180,327,412,488],row):txt(x,294+i*28,s,10,'Helvetica-Bold' if i==0 else 'Helvetica')
para(516,'The local guard keeps four short histories grouped by evidence patterns. Under fast changes, it recovered 175 correct decisions compared with the global guard and made 11 fewer mistakes. It still gave up 162 correct decisions compared with staying adaptive.')
para(616,'Counting a wrong answer as three times the cost of a missed correct answer, the local guard beat always adaptive in nine of ten slow streams and four of ten fast streams. The delay hurt when the environment changed as fast as the feedback arrived.')
para(714,'Next test   /   Can the guard learn using only the result of the action it actually chose? The present simulator also supplies the unchosen outcome, even when the system pauses.')
c.save()

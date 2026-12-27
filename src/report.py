"""Typeset the release v1.1 report and one-page memo, including live SQL results."""
from pathlib import Path
from textwrap import wrap
import pandas as pd
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from .pipeline import OUT

W,H=612,842
M=40
U=W-2*M
ink='#162641'; muted='#4D5E74'; violet='#5244C0'; light='#F2F5FA'
green='#006D56'; red='#AF382D'; white='#FFFFFF'; rule='#DCE3F0'
dashboard_url='https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/'
for name,file in [('R','Inter_400Regular'),('B','Inter_700Bold')]:
    fm.registerFont(TTFont(name,'assets/fonts/'+file+'.ttf'))

def df(name):return pd.read_csv(OUT/(name+'.csv'))
def pval(v):return '<0.001' if v<.001 else f'{v:.3f}'
def num(v,n=2):return f'{v:,.{n}f}'.replace('-','−')
def money(v,n=2):return ('−' if v<0 else '')+'₹'+num(abs(v),n)
def rect(x,y,w,h,bg,r=0):
    c.setFillColor(HexColor(bg)); c.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)
def txt(x,y,s,size=10,font='R',color=ink,right=False):
    c.setFont(font,size);c.setFillColor(HexColor(color))
    (c.drawRightString if right else c.drawString)(x,H-y,str(s))
def para(y,s,w=U,size=10.6,x=M,color=ink,lead=None,font='R'):
    lines=simpleSplit(s,font,size,w)
    for line in lines:
        txt(x,y,line,size,font,color)
        y+=lead or size*1.47
    return y
def head(tag,title,summary):
    global page
    page+=1;c.bookmarkPage('s'+str(page));c.addOutlineEntry(tag,'s'+str(page))
    rect(0,0,W,6,violet)
    txt(M,37,'zippto',16,'B')
    txt(M+65,36,'NIGHT OWL    /    '+tag.upper(),9,'B',violet)
    txt(W-M,36,'28 SEP  –  22 NOV 2026',8.6,'B',muted,True)
    rect(M,51,U,.9,rule)
    txt(M,88,title,min(24,U/fm.stringWidth(title,'B',1)),'B')
    return para(113,summary,size=11.2,color=muted)+15
def foot(source):
    rect(M,794,U,.8,rule)
    txt(M,811,source,8.2,'R',muted)
    txt(W-M,811,('CFO MEMO' if memo else f'{page:02}     /     11'),8.5,'B',violet,True)
    c.showPage()
def h(y,s):
    txt(M,y,s,14,'B');return y+21
def note(y,label,s):
    lines=simpleSplit(s,'R',10.25,U-32)
    height=39+15*len(lines)
    rect(M,y,U,height,'#EEF0FC',8)
    txt(M+15,y+19,label,10.6,'B',violet)
    para(y+36,s,w=U-32,size=10.25,x=M+15,lead=15)
    return y+height+20
def table(y,header,rows,widths,sz=9.4,rh=24,highlight=(),left=(0,),special=()):
    assert sum(widths)==U,(sum(widths),header)
    for j,row in enumerate([header]+rows):
        focus=(j-1 in highlight)
        rect(M,y,U,rh,ink if j==0 else '#E6F5EF' if focus else (light if j%2 else white))
        x=M
        for col,(s,w) in enumerate(zip(row,widths)):
            s=str(s);f='B' if j==0 or focus or col==0 else 'R'
            color=white if j==0 else (red if '−' in s else green) if col in special else ink
            size=min(sz if j else sz-.25,(w-11)/max(.1,fm.stringWidth(s,f,1)))
            assert size>=7.15,(s,size)
            txt(x+7 if col in left else x+w-7,y+rh/2+size*.35,s,size,f,color,col not in left)
            x+=w
        y+=rh
    rect(M,y,U,.7,rule)
    return y+22
def cards(y,items):
    w=(U-18)/3
    for i,(a,b,k) in enumerate(items):
        x=M+i*(w+9);rect(x,y,w,72,ink,8)
        txt(x+12,y+19,a,9,'B','#C6D4EE')
        txt(x+12,y+45,b,19,'B','#A2EFD2' if i==2 else white)
        txt(x+12,y+61,k,8.3,'R','#D2DCF1')
    return y+98
def check(y):
    assert y<803,(page,y)

def first():
    y=head('CFO memo','End the blanket fee waiver','Keep paid nights in Bengaluru. Give Mumbai a four-week trial at ₹25. Pause Gurugram and Hyderabad only after confirming that closing shifts actually saves money.')
    y=cards(y,[('Night contribution','−₹6.32 lakh','29,343 deliveries'),('Margin per night order','−₹21.52','Day orders earn ₹97.17'),('Night repeat rate','85.72%','7,687 of 8,968 buyers')])
    for title,body in [
       ('Store costs consume the operating surplus','Each night order generates ₹48.71 after rider and packaging costs. The store shift adds ₹70.23 per order. All four cities lose money under the current mix, but the loss ranges from ₹1.77 per order in Bengaluru to ₹52.14 in Hyderabad.'),
       ('Free delivery buys frequency at a loss','Removing the ₹25 fee raised orders per assigned user by 14.85% (95% CI 10.09% to 19.83%). It cut contribution before fixed costs by ₹12.48 per assigned user. Scaling paid demand across all four cities still projects an eight-week loss of ₹3.68 lakh.'),
       ('The data do not establish a lasting habit','The weekly lift fell from 36.57% to essentially zero. Conversion increased by 0.35 percentage points, with a confidence interval spanning zero. Night buyers and other customers both averaged about 3.44 day orders after launch.')]:
        y=h(y,title); y=para(y,body)+15
    y=h(y,'Four-week operating decision')
    y=table(y,['Market','Paid orders / shift','Break-even','Action'],[
       ['Bengaluru','42.6','37.2','Keep the ₹25 fee'],
       ['Mumbai','36.7','37.1','Test the ₹25 fee for four weeks'],
       ['Gurugram','21.1','37.7','Pause if >56.0% of cost is avoidable'],
       ['Hyderabad','21.5','36.3','Pause if >59.1% of cost is avoidable']],
       [93,98,79,262],sz=9.6,rh=23,left=(0,3))
    y=note(y,'Risks and stop rule','Paid demand may shift as availability changes. Verify staffing contracts and customer displacement before closing. Retain Mumbai only if cumulative contribution is nonnegative and on-time delivery stays at or above 80%, a proposed service guardrail. Track refunds and daytime orders weekly.')
    check(y);foot('Finance decision   /   Zippto v1.1   /   Costs in INR   /   Eight post-launch weeks')

def audit():
    y=head('Data quality','How 340,249 rows became 316,981 orders','The raw file mixes transactions, reversals, tests and two clocks. Only the last row below restricts the 16-week history to the launch period.')
    rows=[[k.issue,f'{k.rows_in:,}',f'{k.affected:,}',f'{k.rows_out:,}'] for k in df('audit').itertuples()]
    y=table(y,['Step','Rows in','Affected','Rows out'],rows,[202,110,110,110],rh=24,highlight=(5,))
    y=para(y,'The first two rows are repairs and can overlap. The next four rows reconcile exactly. The 143,255 earlier deliveries remain available for baseline comparisons.',size=9.8,color=muted)+15
    for title,s in [
        ('Use the local purchase date','All 102,224 UTC stamps end in Z and match legacy_pos. Convert them to Asia/Kolkata before filtering. App times already use IST. This moves 10,423 raw events across dates, 17,710 across the night boundary and 201 across launch. Night includes 00:00 and excludes 04:00.'),
        ('Reconcile spelling before deduplication','Map the 13 raw city strings to four store cities, including BLR, Bangalore, Bombay, Gurgaon and Hyd. Retain the original strings for audit. Full-row matching would remove just 1,133 copies. After normalizing times and cities, all 3,702 extra events agree on commercial fields. Keep one per full ID, preferring the app record.'),
        ('Remove QA traffic, then attach refunds','The 917 raw test rows collapse to 900 unique events, including 30 cancellations. All missing customer links are tests. Drop them by flag and exclude 8,661 further cancellations. Strip the final -R only after deduplication. All 10,005 unique refunds match their original delivery and none exceeds the sale.'),
        ('Keep the original order as the unit','Refund events can arrive after the last delivery date. Sum the negative amounts by parent ID, reverse the sign once and attach the result to its original city, hour and week. This preserves delivery counts and avoids filtering out late refunds.')]:
        y=h(y,title);y=para(y,s,size=10.2)+13
    check(y);foot('Reconciliation   /   SQL 01 and 05   /   outputs/audit.csv, city_map.csv and validation.csv')

def finance():
    y=head('Unit economics','The ₹70.23 store charge turns nights negative','The average night basket is about ₹100 smaller than a day basket. Riders also cost more at night. Lower order density then magnifies the fixed cost per delivery.')
    econ=df('economics'); base=econ[econ.market=='All'].set_index('band')
    y=h(y,'Contribution bridge per delivered order')
    rows=[]
    for col,label in [('gmv','Gross basket'),('discounts','Discount'),('fees','Delivery fee'),('revenue','Net revenue'),('rider','Rider'),('packaging','Packaging'),('before_store','Before shift cost'),('store_cost','Store shift'),('total_cm','Contribution')]:
        rows.append([label]+[money(base.loc[b,col]/base.loc[b,'orders']) for b in ('Night','Day')])
    y=table(y,['INR per order','Night','Day'],rows,[246,143,143],rh=18,highlight=(3,8),special=(1,2))
    y=para(y,'Net revenue = 22% × (GMV − discount) + fee. Subtract the hourly rider rate, ₹7 packaging and shift cost. Rates are ₹58 at 00–04, ₹42 at 04–06 and 22–24, and ₹34 at 06–22. Round only after aggregation.',size=10.1)+16
    y=h(y,'City economics by hour band')
    rows=[]
    for city in ['Bengaluru','Mumbai','Gurugram','Hyderabad']:
        for b in ['Night','Day']:
            r=econ[(econ.market==city)&(econ.band==b)].iloc[0]
            rows.append([city,b,f'{r.orders:,}']+[num(r[k]/r.orders) for k in ('revenue','rider','packaging','store_cost','total_cm')])
    y=table(y,['City','Band','Orders','Revenue','Rider','Pack','Store','CM'],rows,[94,52,64,75,55,50,68,74],rh=18,left=(0,1),special=(7,))
    y=para(y,'The calendar includes 16 enabled stores × 56 nights = 896 shifts at ₹2,300 each. All had orders. The ledger also retains an expense line for any empty shift. Fixed cost totals ₹2,060,800 against ₹1,429,287 of variable contribution.',size=10.1)+12
    y=note(y,'Where refunds enter','The supplied revenue formula uses gross GMV. Refunds reduce net GMV and enter the refund rate separately. Reversing 22% of refunded value would lower night CM to −₹24.36. A full write-off would lower it to −₹34.44.')
    check(y);foot('Cost sheet and hourly rider rates   /   outputs/economics.csv and hour_city.csv')

def test():
    y=head('Experiment','More orders, with no clear conversion gain','The offer was assigned to customers. Keep every assigned customer in the comparison, including those who never ordered. The primary outcome is night orders per assigned user.')
    y=cards(y,[('Control  /  ₹25','20,902 users','13,589 night orders'),('Free  /  ₹0','21,098 users','15,754 night orders'),('Relative lift','+14.85%','95% CI  +10.09% to +19.83%')])
    y=h(y,'Eight-week results, free minus control')
    tab=df('experiment'); rows=[]
    for i,t in enumerate(tab.iloc[:8].itertuples()):
        name=['Orders / assigned','Conversion (pp)','Orders / buyer','AOV (₹)','Variable CM / user (₹)','Allocated CM / user (₹)','Allocated CM / order (₹)','Repeat (pp)'][i]
        n=4 if i==0 else 2
        rows.append([name,num(t.control,n),num(t.free,n),num(t.delta,n),num(t.low,n)+' to '+num(t.high,n),pval(t.p)])
    y=table(y,['Night outcome','Control','Free','Change','95% CI for change','p'],rows,[153,65,62,63,132,57],rh=21,highlight=(0,4))
    y=para(y,'Conversion is at least one night delivery. Repeat is at least two among buyers. Rates are percentages with changes in percentage points (pp). AOV and orders per buyer compare changing groups of purchasers. Their differences cannot isolate a within-buyer effect.',size=10.2)+16
    y=h(y,'Did randomization hold?')
    y=para(y,'The exact 50/50 split test gives p = 0.341. City composition is similar (chi-square p = 0.492). Prior orders averaged 3.414 vs 3.408 and prior GMV ₹1,973 vs ₹1,962. All 42,000 customers have one assignment dated 28 September. Every observed night fee matches assignment.',size=10.2)+11
    y=para(y,'Free users had 2.95 fewer days of tenure (p = 0.009, standardized difference −0.026). A regression adjusting for city, tenure, prior orders and prior GMV with HC1 robust errors gives +0.0968 orders per user and −₹12.48 variable CM per user. The conclusion holds.',size=10.2)+14
    y=note(y,'Why use variable contribution for the fee decision?','A store shift is shared across both groups. An extra order changes the allocation on other orders. Variable CM measures what the fee changes at fixed staffing. Allocated CM describes the observed accounts and treats the realized shift allocations as fixed.')
    check(y);foot('SQL 04   /   outputs/experiment.csv, balance.csv, adjusted.csv and fee_check.csv')

def novelty():
    y=head('Durability','The early lift fades by week eight','Both groups could order at night. Randomization tests the fee waiver. It cannot establish what would have happened if overnight service had never launched.')
    x=df('weekly')
    y=h(y,'Relative lift in night orders per assigned user')
    rect(M,y,U,184,light,8)
    def sy(v):return y+144-v*2.4
    for v in [0,20,40]:
        rect(M+39,sy(v),U-52,.8,'#B5C3D8')
        txt(M+32,sy(v)+3,str(v)+'%',8.3,'R',muted,True)
    for i,t in enumerate(x.itertuples()):
        a=M+68+59*i; col=violet if t.low>0 else muted
        rect(a-.7,sy(t.lift_hi),1.4,(t.lift_hi-t.lift_lo)*2.4,col)
        for val in [t.lift_hi,t.lift_lo]:rect(a-5,sy(val),10,1,col)
        c.setFillColor(HexColor(col));c.circle(a,H-sy(t.lift_pct),3.7,fill=1,stroke=0)
        txt(a-14,sy(t.lift_hi)-8,num(t.lift_pct,2 if i==7 else 1)+'%',8.5,'B',col)
        txt(a-8,y+177,'W'+str(i+1),8.6,'B',muted)
    y+=201
    y=para(y,'Points show weekly estimates. Bars are pointwise 95% confidence intervals. The final two weekly intervals include zero.',size=9.6,color=muted)+17
    y=h(y,'Compare the same users over time')
    y=table(y,['Period','Control','Free','Gap / week','95% CI for gap','p'],[
        [label]+[num(getattr(t,f),4) for f in ('control','free','delta')]+[num(t.low,4)+' to '+num(t.high,4),pval(t.p)]
        for label,t in zip(['Weeks 1–2','Weeks 7–8','Late minus early'],df('novelty').itertuples())],
        [116,67,67,75,150,57],rh=24,highlight=(2,))
    y=para(y,'For each assignee, subtract the mean of weeks 1–2 from the mean of weeks 7–8. Compare these changes across arms. The offer’s incremental volume fell by 0.0222 orders per user per week. The pattern fits novelty, although changing demand or capacity could also contribute.',size=10.3)+17
    y=h(y,'Do night buyers also order more during the day?')
    y=table(y,['Customers','Users','Pre-launch day orders','Post-launch day orders'],
        [[t.segment,f'{t.users:,}',num(t.pre_day,3),num(t.post_day,3)] for t in df('day_overlap').itertuples()],
        [155,73,147,157],rh=22)
    y=para(y,'The unadjusted difference is about 0.002 day orders per customer. Buying at night is self-selected. The randomized waiver comparison is +0.0326 daytime orders per assigned user (95% CI −0.0260 to +0.0912, p = 0.275). Daytime spillover remains uncertain.',size=10.3)
    check(y);foot('Customer-level contrasts   /   outputs/weekly.csv, novelty.csv and day_overlap.csv')


def decision():
    y=head('City strategy','Repricing alone still leaves a loss','The paid scenario estimates what each market would earn with the ₹25 fee, holding the store network fixed. Scaling actual control behavior allows demand to fall when the subsidy ends.')
    sc=df('scenarios').query("arm=='control'").sort_values('projected_cm',ascending=False)
    y=h(y,'Eight-week scenarios at the same 16 stores')
    rows=[['Observed mix','29,343','−₹631,513','Observed']]
    for r in df('network_scenarios').itertuples():
        rows.append(['All paid' if r.arm=='control' else 'All free',num(r.orders,0),money(r.projected_cm,0),money(r.low,0)+' to '+money(r.high,0)])
    y=table(y,['Fee policy','Orders','Contribution','95% sampling interval'],rows,[118,75,128,211],rh=21,highlight=(1,))
    y=para(y,'For each city, multiply average variable contribution per assigned control user by the full assigned population, then subtract ₹515,200 for 224 shifts. Scale the standard error of the mean by the same population. Sum independent city variances for the network interval.',size=10.4)+17
    y=h(y,'Paid demand and the break-even threshold')
    rows=[[t.city,num(t.per_shift,1),num(t.break_even,1),money(t.projected_cm,0),money(t.low,0)+' to '+money(t.high,0)] for t in sc.itertuples()]
    y=table(y,['City','Orders / shift','Break-even','Paid CM','95% sampling interval'],rows,[96,80,76,95,185],rh=22,special=(3,))
    y=para(y,'Break-even volume equals ₹2,300 divided by paid contribution per order before store cost. Bengaluru clears it. Mumbai misses by about 0.44 orders a shift, and its interval includes positive results. The other two cities are more than 14 orders short.',size=10.4)+16
    y=h(y,'What it would take to justify a pause')
    y=para(y,'A closure only saves money when the avoidable expense exceeds the variable contribution lost. At paid demand, Gurugram would give up about ₹288,698 and Hyderabad ₹304,329. This puts the respective cutoffs at 56.04% and 59.07% of their night budgets, before closure costs.',size=10.4)+14
    y=note(y,'Operating agreement for the next four weeks','Check avoidable wages and closure charges. Track ₹25 demand, contribution, refunds and on-time rates. Review Mumbai coverage if the city misses break-even or falls below 80% on time.')
    y=para(y,'Intervals assume independent users and stable capacity. Changes in queues, rider supply or customer mix could invalidate the projections.',size=9.7,color=muted)
    check(y);foot('Decision model   /   outputs/scenarios.csv and network_scenarios.csv')

def forecasting():
    y=head('Demand planning','Plan for 14,152 orders at the current offer','This four-week baseline starts immediately after the last observed Sunday. It assumes the same footprint and free-delivery mix. Reforecast after any policy change.')
    y=h(y,'Observed night orders and baseline forecast')
    vals=list(df('weekly').orders)+list(df('forecast').orders)
    rect(M,y,U,152,light,7)
    for i,v in enumerate(vals):
        x=M+15+i*42; height=92*v/max(vals);color=violet if i<8 else green
        rect(x,y+121-height,28,height,color,2)
        txt(x+1,y+115-height,num(v,0),8.5,'B',ink)
        txt(x+3,y+139,'W'+str(i+1),8.5,'B',color)
    y+=170
    y=para(y,'Purple shows eight observed weeks. Green repeats the last observed value. Bars start at zero.',size=9.4,color=muted)+15
    y=table(y,['Launch week','Monday','Low scenario','Baseline','High scenario'],
        [[f'W{r.week}',r.start,num(r.downside,0),num(r.orders,0),num(r.upside,0)] for r in df('forecast').itertuples()],
        [105,102,112,101,112],rh=20)
    y=h(y,'How the model was chosen')
    y=para(y,'Train through week 4 and forecast week 5. Move forward one week at a time through week 8, using only data then available. Rank the four candidates by mean absolute error (MAE) in weekly orders.',size=10.4)+12
    rows=[[r.model,num(r.mae,2)] for r in df('forecast_mae').itertuples()]
    y=table(y,['Candidate','Rolling one-week MAE'],rows,[340,192],rh=20,highlight=(0,))
    y=note(y,'Uncertainty is larger than the model ranking suggests','The runner-up missed by only 2.25 more orders on average. The low and high scenarios use the largest validation miss of 99 orders multiplied by the square root of the horizon. Four test weeks cannot support a calibrated prediction interval or establish seasonality.')
    check(y);foot('Forecast origin   /   22 November 2026   /   outputs/backtest.csv and forecast.csv')

def judgment():
    y=head('Methods and AI judgment','What was checked, and what went wrong','AI assisted with SQL, customer-level inference, dashboard code and report layout. The supplied v1.1 files define the metrics. The reference repository served as a comparison point.')
    y=h(y,'A failed customer check')
    y=para(y,'The first AI-generated validation required every event to match a customer and an experiment assignment. It reported 900 apparent failures. Grouping the failures by is_test showed all 900 were QA events. Applying the check to production events left zero unmatched users, and QA traffic remains counted in the audit.')+15
    y=h(y,'A second check caught a presentation error')
    y=para(y,'The chat returned correct city margins but sorted a “lowest margin” query in descending order. The corrected sort puts Hyderabad first. A regression test checks this result as well as the Mumbai week 2 example, which has 647 free and 481 control night orders.')+15
    y=h(y,'How the numbers were verified')
    y=para(y,'An independent pandas calculation reopens the original CSVs, converts UTC using a fixed 330-minute offset, deduplicates by event ID, maps refund parents and computes all 12 answers. The accounting cross-check subtracts the entire shift budget once. A synthetic empty shift test separately checks the ledger logic.')+15
    y=h(y,'Inference and its limits')
    y=para(y,'The estimate is free minus control, with two-sided normal tests and pointwise 95% intervals. For ratios, aggregate each numerator and denominator per customer, then use the variance of (numerator − ratio × denominator) / mean denominator within each arm. Relative lift uses a log-ratio interval. This avoids counting repeated orders as independent users.')+11
    y=para(y,'Holm-adjusted p-values appear separately for the ten outcomes and for the eight weekly tests. The late-versus-early contrast is exploratory. Exposure beyond observed fees, customer interactions, and habits after week 8 are unobserved. Shared stores may make individual-level intervals too narrow.')+15
    y=note(y,'How to reproduce or challenge a result','Run python run_all.py and python tests/verify.py from the project root with the original inputs. The next three pages pair all 12 answers with executable DuckDB queries. The dashboard also provides the answer table as CSV.')
    txt(M,y,'Open interactive dashboard',10.2,'B',violet)
    c.linkURL(dashboard_url,(M,H-y-3,M+175,H-y+12),relative=0)
    txt(M+222,y,'Reference repository and methodology',10.2,'B',violet)
    c.linkURL('https://github.com/jashruti2019/zippto-night-owl',(M+222,H-y-3,W-M,H-y+12),relative=0)
    check(y);foot('AI disclosure   /   tests/verify.py and tests/dashboard.cjs   /   Sources in README.md')

def appendix():
    items=df('answers')
    titles=['Delivered orders across 16 weeks','Net GMV since launch, ranked','Night share of all deliveries','Average gross order value','Delivered within the promised minutes','Contribution per order, including empty shifts','Lowest night contribution per order','Night buyers with at least two orders','Refunded GMV as a share of gross GMV','Removed duplicate events','Raw UTC rows','Night orders per assigned user and relative lift']
    import json
    a=json.loads((OUT/'answers.json').read_text())
    city=[str(t['position'])+'  '+t['city']+' '+money(t['net_gmv_inr']) for t in a[1]]
    def pair(i,key,currency=False):
        return '     /     '.join(t['band']+' '+(money(t[key]) if currency else num(t[key],4)+'%') for t in a[i])
    r=a[7][0];t=a[11][0]
    results=[num(a[0][0]['delivered_orders'],0)+' orders','     '.join(city[:2])+chr(10)+'     '.join(city[2:]),
        num(a[2][0]['night_pct'],4)+'% of 173,726 orders',pair(3,'aov_inr',True),pair(4,'on_time_pct'),
        pair(5,'cm_per_order_inr',True),a[6][0]['city']+' at '+money(a[6][0]['cm_per_order_inr']),
        f"{r['repeat_buyers']:,} of {r['buyers']:,} buyers, or {r['repeat_pct']:.4f}%",
        pair(8,'refund_pct'),num(a[9][0]['duplicate_rows'],0)+' rows',num(a[10][0]['utc_rows'],0)+' rows',
        f"Free {t['free_per_assigned']:.6f}     /     Control {t['control_per_assigned']:.6f}     /     Lift {t['lift_pct']:.4f}%"]
    for i,j in [(0,4),(4,8),(8,12)]:
        y=head('Answer table',f'Business questions {i+1} to {j}','Run sql/01_clean.sql and sql/02_economics.sql in the same DuckDB session first. Amounts are in INR. Unless specified otherwise, purchase dates start on 28 September in IST.')
        for k in range(i,j):
            txt(M,y+3,f'Q{k+1:02}',10,'B',violet)
            txt(M+37,y+3,titles[k],11.5,'B')
            y+=22
            for line in results[k].splitlines():
                txt(M+37,y,line,10.8,'B',green);y+=15
            sql=items.sql.iloc[k].splitlines()
            height=14*len(sql)+20
            rect(M,y,U,height,light,5)
            for z,line in enumerate(sql):
                txt(M+11,y+17+z*14,line,min(10.25,(U-23)/max(1,len(line))/.6),'Courier')
            y+=height+(44 if i==0 else 32)
        check(y-18);foot('DuckDB   /   sql/03_answers.sql   /   Machine-readable results in outputs/answers.csv')

def reports():
    global c,memo,page
    # Narrative is scoped to the supplied release. Refuse to reuse it after data changes.
    assert df('audit').rows_out.tolist()==[340249,340249,336547,335647,326986,316981,173726]
    assert abs(df('experiment').iloc[0].lift_pct-14.8549978)<1e-5
    for memo in (True,False):
        page=0
        filename='Zippto_CFO_Memo' if memo else 'Zippto_Report'
        c=Canvas('docs/'+filename+'.pdf',pagesize=(W,H),invariant=True)
        c.setTitle('Zippto | '+('CFO memo' if memo else 'Midnight delivery review'))
        c.setAuthor('Zippto Night Owl analysis')
        first()
        if not memo:
            audit();finance();test();novelty();decision();forecasting();judgment();appendix()
        c.save()


import streamlit as st
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

st.set_page_config(page_title='Laptop Value Estimator', page_icon='💻', layout='wide')
BASE = Path(__file__).parent
@st.cache_resource
def train():
    df = pd.read_csv(BASE / 'Laptop_price(3).csv').dropna().drop_duplicates()
    X = pd.get_dummies(df.drop(columns='Price'), dtype=int)
    a,b,c,d = train_test_split(X, df.Price, test_size=.2, random_state=42)
    model = LinearRegression().fit(a,c)
    return df, X, model, d, model.predict(b)

df, X, model, actual, predicted = train()
catalog = pd.read_csv(BASE / 'laptop_models.csv')
import html
import base64

mode = st.sidebar.radio('Appearance', ['Light', 'Dark'], horizontal=True)
dark = mode == 'Dark'
bg, panel, ink, muted, border = ('#101c22','#182b33','#f0fdfa','#a8c5c5','#36505a') if dark else ('#f4faf9','#ffffff','#163b3a','#52716e','#d4e7e4')
st.markdown(f"""<style>
.stApp, [data-testid="stAppViewContainer"] {{background:{bg};color:{ink};}}
[data-testid="stSidebar"], [data-testid="stHeader"] {{background:{panel};}}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label,.stApp [data-testid="stMetricValue"] {{color:{ink};}}
[data-baseweb="select"] > div, [data-baseweb="input"] > div {{background:{panel};color:{ink};border-color:{border};}}
[data-baseweb="select"] span, input {{color:{ink} !important;}}
.stButton button,.stDownloadButton button {{background:#087f72;color:white;border:0;border-radius:12px;min-height:44px;}}
.stButton button p,.stDownloadButton button p {{color:white;}}
.hero {{background:linear-gradient(120deg,#087f72,#16a394);padding:28px;border-radius:22px;color:white;margin-bottom:20px;}}
.hero h1,.hero p {{color:white; margin:0;}}
.quote {{background:linear-gradient(120deg,#087f72,#16a394);color:white;padding:32px;border-radius:22px;animation:appear .6s ease-out;}}
.quote strong {{font-size:clamp(32px,5vw,56px);display:block;}}
@keyframes appear {{from {{opacity:0;transform:translateY(15px);}} to {{opacity:1;transform:translateY(0);}}}}
@media(prefers-reduced-motion:reduce) {{.quote {{animation:none;}}}}
</style>""",unsafe_allow_html=True)
st.sidebar.title('LaptopValue')
st.sidebar.caption('Smart device valuation')
page = st.sidebar.radio('Navigation',['Resale Estimator','ML Price Prediction','Data Analysis','Model Results'])

def laptop_image(brand):
    name=html.escape(str(brand))
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="220" viewBox="0 0 360 220"><rect x="55" y="15" width="250" height="165" rx="12" fill="#263e46"/><rect x="65" y="25" width="230" height="145" rx="5" fill="#d1f4ed"/><path d="M55 180 H305 L340 201 Q340 210 325 210 H35 Q20 210 20 201 Z" fill="#91a9ae"/><text x="180" y="105" text-anchor="middle" font-family="Arial" font-size="28" font-weight="bold" fill="#087f72">{name}</text></svg>'
    return 'data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()

def field(label, options, key):
    saved=st.session_state.get('saved_'+key,options[0])
    if saved not in options: saved=options[0]
    v=st.selectbox(label,options,index=options.index(saved),key='widget_'+key+str(options) if key in ('series','laptop') else 'widget_'+key)
    st.session_state['saved_'+key]=v
    return v

def go(step):
    st.session_state.stage=step
    st.rerun()

if page == 'Resale Estimator':
    st.markdown('<div class="hero"><h1>Find your laptop’s value</h1><p>Choose your device. Check its condition. Get an estimated resale value.</p></div>',unsafe_allow_html=True)
    st.caption('Educational estimate • Not a live market quotation')
    stage=st.session_state.setdefault('stage',1)
    st.progress(stage/3,text=f'Step {stage} of 3 — '+['Device details','Condition assessment','Your valuation'][stage-1])
    s=st.session_state
    if stage==1:
        st.subheader('Choose your brand')
        brands=sorted(catalog.Brand.unique())
        for i in range(0,len(brands),4):
            for col,b in zip(st.columns(4),brands[i:i+4]):
                with col:
                    if st.button(str(b),key='brand_'+str(b),use_container_width=True):
                        s.saved_brand=b
        brand=s.get('saved_brand',brands[0]); s.saved_brand=brand
        st.caption('Selected brand: '+brand)
        c1,c2=st.columns([2,1])
        with c1:
            subset=catalog[catalog.Brand==brand]
            series=field('Series',sorted(subset.Series.unique()),'series')
            laptop=field('Model',sorted(subset[subset.Series==series].Model.unique()),'laptop')
            if laptop=='Other model':
                s.custom_model=st.text_input('Enter exact model name',value=s.get('custom_model',''))
            processor=field('Processor',['Intel Core i3','Intel Core i5','Intel Core i7','Intel Core i9','Intel Core Ultra 5','Intel Core Ultra 7','AMD Ryzen 3','AMD Ryzen 5','AMD Ryzen 7','AMD Ryzen 9','Apple M1','Apple M2','Apple M3','Apple M4','Other'],'processor')
            field('Processor generation (if applicable)',['Not applicable / unknown']+[str(i) for i in range(6,15)],'generation')
            a,b=st.columns(2)
            with a:
                field('RAM (GB)',[4,8,16,24,32,64],'ram')
                field('Storage type',['SSD','HDD','Both'],'drive')
            with b:
                field('Storage (GB)',[128,256,512,1000,2000],'storage')
                field('Graphics',['Integrated','NVIDIA dedicated','AMD dedicated','Apple integrated','Other'],'gpu')
        with c2:
            st.markdown(f'<img src="{laptop_image(brand)}" style="width:100%;max-width:360px" alt="Illustrative laptop">',unsafe_allow_html=True)
            st.caption('Illustrative laptop image, not an exact product photo')
        if st.button('Continue to condition →',use_container_width=True):
            if laptop=='Other model' and not s.get('custom_model','').strip(): st.warning('Enter your model name first.')
            else: go(2)
    elif stage==2:
        st.subheader('Tell us about your laptop')
        a,b=st.columns(2)
        with a:
            s.saved_price=st.number_input('Original purchase price (INR)',min_value=1000,max_value=1000000,value=s.get('saved_price',50000),step=1000,key='price_input')
            field('Laptop age',['Under 1 year','1–2 years','2–3 years','3–5 years','Over 5 years'],'age')
            field('Body condition',['Excellent','Good','Average','Poor'],'condition')
            field('Screen condition',['Working normally','Minor defects','Major defects'],'screen')
        with b:
            field('Battery condition',['Good','Average','Poor'],'battery')
            field('Keyboard and touchpad',['Working normally','Some issues','Not working'],'keyboard')
            field('Original charger available?',['Yes','No'],'charger')
        a,b=st.columns(2)
        if a.button('← Back'): go(1)
        if b.button('Get estimated resale value',use_container_width=True): go(3)
    else:
        brand=s.saved_brand; laptop=s.saved_laptop if s.saved_laptop!='Other model' else s.custom_model
        age,condition,screen,battery,keyboard,charger=[s['saved_'+k] for k in ['age','condition','screen','battery','keyboard','charger']]
        price=s.saved_price
        factors = [{'Under 1 year':.8,'1–2 years':.65,'2–3 years':.5,'3–5 years':.35,'Over 5 years':.2}[age], {'Excellent':1,'Good':.9,'Average':.75,'Poor':.5}[condition], {'Working normally':1,'Minor defects':.85,'Major defects':.5}[screen], {'Good':1,'Average':.9,'Poor':.75}[battery], {'Working normally':1,'Some issues':.9,'Not working':.7}[keyboard], 1 if charger=='Yes' else .95]
        value=price
        for f in factors: value *= f
        st.subheader(f'{brand} {laptop}')
        st.write(f'{s.saved_processor} | {s.saved_ram} GB RAM | {s.saved_storage} GB {s.saved_drive}')
        st.markdown(f'<div class="quote">Illustrative resale estimate<strong>₹{value:,.0f}</strong>Based on your purchase price and condition</div>',unsafe_allow_html=True)
        disclaimer='Calculated from purchase price × assumed age and condition factors. Brand, model and specifications identify the device but do not independently affect this estimate. Not trained on resale transactions.'
        st.caption(disclaimer)
        report={'Brand':brand,'Series':s.saved_series,'Model':laptop,'Processor':s.saved_processor,'Generation':s.saved_generation,'RAM (GB)':s.saved_ram,'Storage (GB)':s.saved_storage,'Storage type':s.saved_drive,'Graphics':s.saved_gpu,'Purchase price (INR)':price,'Age':age,'Body condition':condition,'Screen':screen,'Battery':battery,'Keyboard':keyboard,'Charger':charger,'Estimated resale (INR)':round(value,2)}
        st.dataframe(pd.DataFrame(list(report.items()),columns=['Detail','Value']).astype(str),hide_index=True,use_container_width=True)
        report_text='LaptopValue — Valuation Report\n'+'\n'.join(f'{k}: {v}' for k,v in report.items())+'\n\n'+disclaimer+'\nDeveloped by Abhishek'
        st.download_button('Download valuation report',report_text,file_name='laptop_valuation.txt',mime='text/plain',use_container_width=True)
        a,b=st.columns(2)
        if a.button('← Edit condition'): go(2)
        if b.button('Start another valuation'): go(1)
elif page == 'ML Price Prediction':
    st.title('Original ML price prediction')
    brand = st.selectbox('Brand', sorted(df.Brand.unique()))
    speed = st.number_input('Processor speed',float(df.Processor_Speed.min()),float(df.Processor_Speed.max()),float(df.Processor_Speed.median()))
    ram = st.selectbox('RAM',sorted(df.RAM_Size.unique()))
    storage = st.selectbox('Storage',sorted(df.Storage_Capacity.unique()))
    screen = st.number_input('Screen size',float(df.Screen_Size.min()),float(df.Screen_Size.max()),float(df.Screen_Size.median()))
    weight = st.number_input('Weight',float(df.Weight.min()),float(df.Weight.max()),float(df.Weight.median()))
    if st.button('Predict price'):
        row = pd.DataFrame({'Brand':[brand],'Processor_Speed':[speed],'RAM_Size':[ram],'Storage_Capacity':[storage],'Screen_Size':[screen],'Weight':[weight]})
        row = pd.get_dummies(row,dtype=int).reindex(columns=X.columns,fill_value=0)
        st.metric('Predicted price',f'{model.predict(row)[0]:,.2f}')
        st.caption('Dataset currency unspecified; this is not a resale valuation.')
elif page == 'Data Analysis':
    st.title('Data Analysis')
    st.dataframe(df)
    st.write('Dataset shape:',df.shape)
    st.dataframe(df.describe())
    st.subheader('Average price by brand')
    st.bar_chart(df.groupby('Brand').Price.mean())
    st.subheader('Price distribution')
    st.bar_chart(df.Price.value_counts(bins=20,sort=False).rename(index=str))
    st.subheader('RAM vs price')
    st.scatter_chart(df,x='RAM_Size',y='Price')
else:
    st.title('Original Linear Regression Results')
    a,b,c = st.columns(3)
    a.metric('R²',f'{r2_score(actual,predicted):.5f}')
    b.metric('MAE',f'{mean_absolute_error(actual,predicted):.2f}')
    c.metric('RMSE',f'{mean_squared_error(actual,predicted)**.5:.2f}')
    results = pd.DataFrame({'Actual':actual.to_numpy(),'Predicted':predicted})
    st.scatter_chart(results,x='Actual',y='Predicted')
    st.dataframe(results)
    st.caption('These metrics evaluate the original dataset model, not the rule-based resale estimator.')

st.divider()
st.caption('Developed by Abhishek • LaptopValue')
st.sidebar.caption('Developed by Abhishek')

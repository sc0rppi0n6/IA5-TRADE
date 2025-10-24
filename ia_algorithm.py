import pandas as pd, numpy as np, os
from sklearn.ensemble import RandomForestClassifier
import pandas_ta as ta
RISK_PROFILES={'Conservador':{'sl_pct':0.01,'tp_pct':0.025},'Moderado':{'sl_pct':0.015,'tp_pct':0.04},'Agresivo':{'sl_pct':0.025,'tp_pct':0.06}}
def run_full_analysis(pair,timeframe,limit,risk_profile):
    try:
        rng=pd.date_range(end=pd.Timestamp.now(),periods=limit,freq='T' if timeframe=='15m' else 'H')
        np.random.seed(42)
        price=np.cumsum(np.random.randn(len(rng))*0.5)+100
        df=pd.DataFrame({'timestamp':rng,'open':price,'high':price+np.random.rand(len(rng))*1.5,'low':price-np.random.rand(len(rng))*1.5,'close':price+np.random.randn(len(rng))*0.2,'volume':np.random.randint(100,1000,len(rng))})
        df.set_index('timestamp',inplace=True)
        df['RSI_14']=ta.rsi(df['close'],length=14)
        macd=ta.macd(df['close'])
        df['MACD_12_26_9']=macd['MACD_12_26_9']
        df['MACDs_12_26_9']=macd['MACDs_12_26_9']
        df.dropna(inplace=True)
        velas_futuras=3;umbral_subida=0.005
        df['future_close']=df['close'].shift(-velas_futuras)
        df['price_change_pct']=(df['future_close']-df['close'])/df['close']
        df['target']=(df['price_change_pct']>umbral_subida).astype(int)
        df.dropna(inplace=True)
        if df['target'].nunique()<2: return {"error":"Datos insuficientes para entrenar el modelo."}
        features=['open','high','low','close','volume','RSI_14','MACD_12_26_9','MACDs_12_26_9']
        X=df[features];y=df['target']
        model=RandomForestClassifier(n_estimators=50,random_state=42,n_jobs=-1);model.fit(X,y)
        X_pred=X.iloc[[-1]];probabilities=model.predict_proba(X_pred)[0];prob_up=float(probabilities[1]);prob_down=float(probabilities[0])
        UMBRAL=0.65;signal="NEUTRAL"
        if prob_up>UMBRAL:signal="COMPRA"
        elif prob_down>UMBRAL:signal="VENTA"
        current_price=float(df['close'].iloc[-1])
        sl_pct=RISK_PROFILES.get(risk_profile,RISK_PROFILES['Moderado'])['sl_pct']
        tp_pct=RISK_PROFILES.get(risk_profile,RISK_PROFILES['Moderado'])['tp_pct']
        sl_price,tp_price=None,None
        if signal=="COMPRA":sl_price=current_price*(1-sl_pct);tp_price=current_price*(1+tp_pct)
        elif signal=="VENTA":sl_price=current_price*(1+sl_pct);tp_price=current_price*(1-tp_pct)
        plot_df=df.tail(60).reset_index();plot_df['timestamp']=plot_df['timestamp'].astype(str)
        return {"signal":signal,"prob_up":prob_up,"prob_down":prob_down,"current_price":current_price,"sl_price":sl_price,"tp_price":tp_price,"risk_profile":risk_profile,"chart_data":plot_df.to_dict(orient='records'),"pair":pair,"timeframe":timeframe}
    except Exception as e:
        return {"error":str(e)}

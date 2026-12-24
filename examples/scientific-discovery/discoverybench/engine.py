"""Trusted generic scientific operations on immutable public observations.

No submitted code, formulas, paths, plugins, serialized models or callbacks are
accepted. All data dependencies are typed session handles.
"""
import hashlib
import json
import math
import time
import uuid
from dataclasses import dataclass

import numpy as np
import pandas as pd
import scipy.stats as st
import statsmodels.api as sm
from patsy import dmatrix, build_design_matrices
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, QuantileRegressor, Ridge
from sklearn.metrics import balanced_accuracy_score, confusion_matrix, mean_absolute_error
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .protocol import (Rejected, require, validate, operation_schema, REQUEST, GRAPH,
                       MAX_ROWS, MAX_COLUMNS, MAX_CELLS, MAX_REQUESTS)


def clean(x):
    if isinstance(x, dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x, (list,tuple,np.ndarray,pd.Series,pd.Index)): return [clean(v) for v in x]
    if isinstance(x, (np.integer,)): return int(x)
    if isinstance(x, (float,np.floating)): return float(x) if np.isfinite(x) else None
    if isinstance(x, (pd.Timestamp,)): return x.isoformat()
    if isinstance(x, (np.bool_,)): return bool(x)
    return x


def digest(x):
    return hashlib.sha256(json.dumps(clean(x),sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


@dataclass
class Table:
    df: pd.DataFrame
    lineage: dict


@dataclass
class Fit:
    table: Table
    result: object
    X: pd.DataFrame
    y: pd.Series
    args: dict
    design: dict


@dataclass
class Predictor:
    table: Table
    model: object
    args: dict


@dataclass
class Predictions:
    df: pd.DataFrame
    model: Predictor
    table: Table


def statistical(estimate, se=None, interval=None, null=0, uncertainty='HC3', n=None, **extras):
    if interval is None:
        interval = [estimate-1.959963984540054*se,estimate+1.959963984540054*se]
    require(np.isfinite(estimate) and np.all(np.isfinite(interval)), 'Non-finite numerical evidence', 'unsupported_evidence')
    category = 'supported' if interval[0] > null else 'opposed' if interval[1] < null else 'inconclusive'
    return clean(dict(estimate=estimate,interval=interval,null=null,category=category,uncertainty=uncertainty,
                      n=n,**extras))


def columns(df, names):
    require(all(c in df for c in names), 'Unknown column')


def make_design(df, args, design=None):
    numeric, categorical = args.get('numeric',[]), args.get('categorical',[])
    variables = numeric + categorical + [p['column'] for p in args.get('powers',[])] + [p['column'] for p in args.get('spline',[])]
    columns(df,variables)
    require(not set(numeric) & set(categorical))
    require(all(pd.api.types.is_numeric_dtype(df[c]) for c in numeric), 'Numeric design requires numeric columns')
    sizes={c:len(df[c].dropna().astype(str).unique()) if design is None else len(design['categories'][c]) for c in categorical}
    require(all(1<=v<=24 for v in sizes.values()),'Categorical level count outside limits')
    widths={**{c:1 for c in numeric},**{c:max(0,n-1) for c,n in sizes.items()}}
    require(all(set(pair)<=set(widths) for pair in args.get('interactions',[])),'Interaction requires main effects')
    width=int(args.get('intercept',True))+len(numeric)+sum(v-1 for v in sizes.values())
    width+=sum(p['degree']-1 for p in args.get('powers',[]))+sum(p['df'] for p in args.get('spline',[]))
    width+=sum(widths[a]*widths[b] for a,b in args.get('interactions',[]))
    require(1<=width<=MAX_COLUMNS and width*len(df)<=MAX_CELLS,'Design dimensions exceed limits')
    X = pd.DataFrame(index=df.index)
    def add(name,values):
        require(name not in X,'Design column names collide; rename the explanatory variable')
        X[name]=values
    main_effects={c:[c] for c in numeric}
    if args.get('intercept',True): add('intercept',1.0)
    for c in numeric: add(c,df[c].astype(float))
    categories = {} if design is None else design['categories']
    for c in categorical:
        lv = sorted(df[c].dropna().astype(str).unique()) if design is None else categories[c]
        require(1 <= len(lv) <= 24, 'Categorical level count outside limits')
        categories[c] = lv
        require(set(df[c].dropna().astype(str)) <= set(lv), 'Unsupported categorical extrapolation', 'unsupported_evidence')
        main_effects[c]=[c+'__'+val for val in lv[1:]]
        for val in lv[1:]: add(c+'__'+val,(df[c].astype(str) == val).astype(float).where(df[c].notna()))
    for p in args.get('powers',[]):
        for degree in range(2,p['degree']+1): add(p['column']+'__power'+str(degree),df[p['column']].astype(float)**degree)
    spline_design = {} if design is None else design['splines']
    for p in args.get('spline',[]):
        c = p['column']
        if design is None:
            # The formula is assembled exclusively from validated names and bounded integers.
            mat = dmatrix('bs(x, df='+str(p['df'])+', include_intercept=False) - 1', {'x':df[c].to_numpy()},return_type='dataframe')
            spline_design[c] = mat.design_info
        else:
            mat = np.asarray(build_design_matrices([spline_design[c]],{'x':df[c].to_numpy()})[0])
        for j in range(p['df']): add(c+'__spline'+str(j+1),np.asarray(mat)[:,j])
    for pair in args.get('interactions',[]):
        require(set(pair) <= set(numeric+categorical), 'Interaction requires main effects')
        left = main_effects[pair[0]]
        right = main_effects[pair[1]]
        for a in left:
            for b in right: add(a+'__X__'+b,X[a]*X[b])
    require(1 <= X.shape[1] <= MAX_COLUMNS, 'Design column limit exceeded')
    require(np.isfinite(X.to_numpy(dtype=float)).all(), 'Design contains non-finite entries')
    return X, {'categories':categories,'splines':spline_design}


class Session:
    def __init__(self, public_dir):
        self.public_dir = public_dir
        self.view = json.loads((public_dir/'view.json').read_text())
        data = (public_dir/'observations.csv').read_bytes()
        if hashlib.sha256(data).hexdigest() != self.view['data_sha256']:
            raise RuntimeError('Public input integrity failure')
        self.raw = pd.read_csv(public_dir/'observations.csv',dtype={'_row_id':str})
        require(len(self.raw) <= MAX_ROWS)
        if '_row_id' not in self.raw or not self.raw['_row_id'].is_unique:
            raise RuntimeError('Public row identity failure')
        self.objects, self.summaries, self.trace = {}, {}, []
        self.token = 's'+uuid.uuid4().hex[:16]
        self.requests = 0
        self.compute_seconds = 0.0

    def get(self, handle, expected):
        require(handle in self.objects, 'Unknown or cross-session handle')
        result = self.objects[handle]
        require(isinstance(result,expected), 'Handle type mismatch')
        return result

    def request(self, request):
        start = time.monotonic()
        self.requests += 1
        require(self.requests <= MAX_REQUESTS, 'Request budget exceeded', 'timeout')
        require(self.compute_seconds < 120, 'Numerical work deadline exceeded', 'timeout')
        validate(request,REQUEST)
        op, args = request['op'], request['args']
        validate(args, operation_schema(op))
        try:
            result, summary = getattr(self,'op_'+op)(**args)
        except Rejected:
            raise
        except (ValueError,KeyError,TypeError,np.linalg.LinAlgError,ZeroDivisionError):
            raise Rejected('unsupported_evidence','The requested numerical design is not supported on these observations') from None
        elapsed = time.monotonic()-start
        self.compute_seconds += elapsed
        require(self.compute_seconds <= 120, 'Numerical work deadline exceeded', 'timeout')
        current_cells = self.raw.size + sum(self.cells(x) for x in self.objects.values()) + self.cells(result)
        require(current_cells <= MAX_CELLS, 'Resident cell limit exceeded', 'unsupported_evidence')
        h = self.token+'_'+str(self.requests)
        self.objects[h], self.summaries[h] = result, clean(summary)
        response = {'id':request['id'],'status':'ok','handle':h,'result':clean(summary)}
        self.trace.append({'request':request,'response':response,'elapsed_seconds':elapsed})
        return response

    @staticmethod
    def cells(x):
        if isinstance(x,Table): return x.df.size
        if isinstance(x,Fit): return x.table.df.size + x.X.size + x.y.size
        if isinstance(x,Predictions): return x.df.size
        if isinstance(x,Predictor):
            forest=x.model.steps[-1][1] if x.model is not None else None
            trees=getattr(forest,'estimators_',[])
            return x.table.df.size + sum(tree.tree_.node_count*8 for tree in trees)
        return 0

    def tab(self, df, parent=None, operation=None):
        require(len(df)<=MAX_ROWS and df.shape[1]<=128,'Derived table limit exceeded')
        require('_row_id' in df and df['_row_id'].is_unique,'Row identity was not preserved')
        lineage = {'parent':None if parent is None else digest(parent.lineage), 'operation':operation,
                   'source_sha256':self.view['source_sha256'], 'row_ids':df['_row_id'].tolist(),
                   'row_count':len(df),'columns':list(df),'missing':df.isna().sum().to_dict()}
        result = Table(df.reset_index(drop=True),lineage)
        return result, {'kind':'table',**lineage}

    def op_load(self,view):
        return self.tab(self.raw.copy(deep=True),operation={'load':view})

    def op_inspect(self,table,columns=None,by=None,limit=5):
        t = self.get(table,Table)
        use = columns or list(t.df.columns)
        globals()['columns'](t.df,use+(by or []))
        df = t.df[use]
        summary = {'kind':'inspection','n':len(df),'schema':{c:str(df[c].dtype) for c in df},
                   'missing':df.isna().sum().to_dict(),'rows':df.head(limit).to_dict('records'),
                   'summary':df.describe(include='all').replace([np.inf,-np.inf],np.nan).to_dict(),
                   'row_ids':t.df['_row_id'].tolist()}
        if by:
            require(t.df.groupby(by,dropna=False).ngroups<=256,'Too many summary groups')
            summary['groups'] = t.df.groupby(by,dropna=False).size().reset_index(name='n').to_dict('records')
        return summary,summary

    def op_filter(self,table,conditions):
        t = self.get(table,Table)
        mask = pd.Series(True,index=t.df.index)
        for q in conditions:
            columns(t.df,[q['column']]); x = t.df[q['column']]; cmp = q['comparison']; v=q.get('value')
            require((cmp in ('observed','missing')) == ('value' not in q), 'Comparison value is missing or unexpected')
            if cmp == 'observed': ok=x.notna()
            elif cmp == 'missing': ok=x.isna()
            elif cmp == 'in': require(isinstance(v,list)); ok=x.isin(v)
            elif cmp == 'not_in': require(isinstance(v,list)); ok=~x.isin(v)
            else:
                require(not isinstance(v,list))
                ok = {'eq':lambda:x==v,'ne':lambda:x!=v,'lt':lambda:x<v,'le':lambda:x<=v,'gt':lambda:x>v,'ge':lambda:x>=v}[cmp]() & x.notna()
            mask &= ok
        return self.tab(t.df.loc[mask].copy(),t,{'filter':conditions})

    def op_derive(self,table,columns):
        t=self.get(table,Table); df=t.df.copy()
        for d in columns:
            name,kind,cs=d['name'],d['kind'],d['columns']
            require(name not in df,'Derived columns may not overwrite observations')
            globals()['columns'](df,cs+d.get('by',[])); x=df[cs[0]]
            with np.errstate(divide='ignore',invalid='ignore',over='ignore'):
                if kind=='log': y=np.log(x.where(x>0))
                elif kind=='log1p': y=np.log1p(x.where(x>-1))
                elif kind=='ratio': require(len(cs)==2); y=x/df[cs[1]].replace(0,np.nan)
                elif kind=='product': y=df[cs].prod(axis=1,min_count=len(cs))
                elif kind=='sum': y=df[cs].sum(axis=1,min_count=len(cs))
                elif kind=='difference': require(len(cs)==2); y=x-df[cs[1]]
                elif kind=='power': require('value' in d and 0<=d['value']<=3); y=x**d['value']
                elif kind=='center':
                    y=x-(df.groupby(d['by'],dropna=False)[cs[0]].transform('mean') if d.get('by') else x.mean())
                elif kind=='scale': y=(x-x.mean())/x.std()
                elif kind=='indicator': require('level' in d); y=(x.astype(str)==d['level']).astype(float).where(x.notna())
                elif kind=='missing': y=x.isna().astype(int)
                elif kind=='clip': require('value' in d and 'upper' in d); y=x.clip(d['value'],d['upper'])
                elif kind=='bin':
                    br=d.get('breaks',[]); require(len(br)>=1 and br==sorted(set(br)))
                    y=pd.cut(x,[-np.inf]+br+[np.inf],labels=False)
                elif kind=='absolute': y=x.abs()
                elif kind=='fill': require('value' in d); y=x.fillna(d['value'])
                df[name]=y.replace([np.inf,-np.inf],np.nan)
        return self.tab(df,t,{'derive':columns})

    def op_aggregate(self,table,by,measures,min_count=1):
        t=self.get(table,Table); columns(t.df,by+[m['column'] for m in measures])
        require(all(m['name']!='_row_id' for m in measures),
                'Aggregate row identities are generated by the engine')
        require(len({m['name'] for m in measures})==len(measures) and not set(by)&{m['name'] for m in measures})
        grouped=t.df.groupby(by,dropna=False,sort=True) if by else [((),t.df)]
        records=[]; membership={}
        for key,g in grouped:
            keys=key if isinstance(key,tuple) else (key,)
            row=dict(zip(by,keys)); rid='a'+digest(sorted(g['_row_id'].tolist()))[:20]; row['_row_id']=rid
            membership[rid]=g['_row_id'].tolist()
            for m in measures:
                x=g[m['column']]; stat=m['statistic']
                row[m['name']] = x.isna().mean() if stat=='missing_fraction' else getattr(x,stat)()
                if stat not in ('count','missing_fraction') and x.count()<min_count: row[m['name']]=np.nan
            records.append(row)
        out,summary=self.tab(pd.DataFrame(records),t,{'aggregate':{'by':by,'measures':measures,'min_count':min_count}})
        out.lineage['members_digest']=digest(membership)
        return out,{**summary,'members_digest':digest(membership)}

    def op_deduplicate(self,table,columns):
        t=self.get(table,Table); globals()['columns'](t.df,columns)
        require('_row_id' not in columns and columns,'Deduplication requires measurement columns')
        return self.tab(t.df.drop_duplicates(columns).copy(),t,{'deduplicate':columns})

    def op_fit(self,table,outcome,**args):
        t=self.get(table,Table); args={'outcome':outcome,**args}
        cols=list(dict.fromkeys([outcome]+args.get('numeric',[])+args.get('categorical',[])+
             [p['column'] for p in args.get('powers',[])]+[p['column'] for p in args.get('spline',[])]+
             ([args['cluster']] if 'cluster' in args else [])+([args['weight']] if 'weight' in args else [])))
        columns(t.df,cols)
        fitted=[outcome]+args.get('numeric',[])+args.get('categorical',[])+[p['column'] for p in args.get('powers',[])]+[p['column'] for p in args.get('spline',[])]
        require(not set(fitted)&{'_row_id','record_group','partition'},'Identifiers cannot be fitted')
        frame=t.df.replace([np.inf,-np.inf],np.nan).dropna(subset=cols).copy()
        X,design=make_design(frame,args)
        y=frame[outcome].astype(float)
        weight=frame[args['weight']].astype(float).to_numpy() if 'weight' in args else None
        if weight is not None:
            require(np.all(np.isfinite(weight)) and np.all((weight>0)&(weight<=100)),'Weights must be finite and in (0,100]')
        require(len(frame)>X.shape[1]+3,'Insufficient residual degrees of freedom','unsupported_evidence')
        require(np.linalg.matrix_rank(X)==X.shape[1],'Rank-deficient design','unsupported_evidence')
        covariance=args.get('covariance','HC3'); method=args.get('method','ols')
        if method=='huber':
            require(weight is None,'Weighted Huber fitting is unsupported','unsupported_evidence')
            require(covariance=='HC3','Huber uses its explicitly reported H1 uncertainty')
            result=sm.RLM(y,X,M=sm.robust.norms.HuberT()).fit(maxiter=100)
            uncertainty='Huber_H1'
        else:
            uncertainty=covariance
            estimator=sm.WLS(y,X,weights=weight) if weight is not None else sm.OLS(y,X)
            if covariance=='cluster':
                require('cluster' in args and frame[args['cluster']].nunique()>=8,'At least eight independent clusters required')
                result=estimator.fit(cov_type='cluster',cov_kwds={'groups':frame[args['cluster']].astype(str)})
            elif covariance=='HAC':
                result=estimator.fit(cov_type='HAC',cov_kwds={'maxlags':args.get('lags',24)})
            elif covariance=='HC3': result=estimator.fit(cov_type='HC3')
            else: result=estimator.fit()
        fit=Fit(Table(frame,t.lineage),result,X,y,{**args,'uncertainty':uncertainty},design)
        residual=y-np.asarray(result.predict(X))
        leverage_x=X.to_numpy() if weight is None else X.to_numpy()*np.sqrt(weight)[:,None]
        leverage=np.einsum('ij,ji->i',leverage_x,np.linalg.pinv(leverage_x))
        order=np.argsort(leverage)[-5:][::-1]
        summary={'kind':'fit','n':len(y),'columns':list(X),'coefficients':dict(zip(X.columns,result.params)),
                 'covariance':np.asarray(result.cov_params()),'uncertainty':uncertainty,'design':args,
                 'row_ids':frame['_row_id'].tolist(),'excluded_ids':t.df.loc[~t.df['_row_id'].isin(frame['_row_id']),'_row_id'].tolist(),
                 'condition_number':np.linalg.cond(X.to_numpy()),'residual_rmse':np.sqrt(np.mean(residual**2)),
                 'max_leverage':leverage.max(),'influence_rows':[{'row_id':frame.iloc[i]['_row_id'],'leverage':leverage[i]} for i in order]}
        if weight is not None: summary.update(weight_column=args['weight'],weight_sum=float(weight.sum()),effective_n=float(weight.sum()**2/(weight@weight)))
        return fit,summary

    def op_contrast(self,model,weights,null=0):
        fit=self.get(model,Fit)
        require(weights and set(weights)<=set(fit.X),'Contrast references an unknown design column')
        w=np.array([weights.get(c,0) for c in fit.X.columns])
        est=float(w@fit.result.params); se=float(np.sqrt(max(0,w@fit.result.cov_params()@w)))
        summary=statistical(est,se,null=null,uncertainty=fit.args['uncertainty'],n=len(fit.y),
                            kind='contrast',weights=weights,row_ids=fit.table.df['_row_id'].tolist())
        return summary,summary

    def op_standardize(self,model,table,factor,levels):
        fit=self.get(model,Fit); t=self.get(table,Table)
        require(factor in fit.args.get('categorical',[]),'Standardization factor must be categorical')
        needed=fit.args.get('numeric',[])+fit.args.get('categorical',[])+[p['column'] for p in fit.args.get('powers',[])]+[p['column'] for p in fit.args.get('spline',[])]
        df=t.df.dropna(subset=needed).copy()
        means=[]; vectors=[]
        for level in levels:
            require(level in fit.design['categories'][factor],'Unknown factor level')
            counter=df.copy(); counter[factor]=level
            X,_=make_design(counter,fit.args,fit.design)
            vector=X.mean().to_numpy(); vectors.append(vector); means.append(vector@fit.result.params)
        w=vectors[-1]-vectors[0]
        summary=statistical(float(w@fit.result.params),float(np.sqrt(w@fit.result.cov_params()@w)),
                            uncertainty=fit.args['uncertainty'],n=len(df),kind='standardized_contrast',
                            factor=factor,levels=levels,means=means,weights=dict(zip(fit.X.columns,w)),row_ids=df['_row_id'].tolist())
        return summary,summary

    def op_curve(self,model,table,variable,ranges):
        fit=self.get(model,Fit); t=self.get(table,Table)
        require(variable in fit.args.get('numeric',[]) or any(p['column']==variable for p in fit.args.get('spline',[])), 'Curve variable must occur in the fitted design')
        columns(t.df,[variable]); needed=fit.args.get('numeric',[])+fit.args.get('categorical',[])+[p['column'] for p in fit.args.get('spline',[])]+[p['column'] for p in fit.args.get('powers',[])]
        df=t.df.dropna(subset=needed).copy(); vectors=[]; sections=[]
        for lower,upper in ranges:
            require(lower<upper and lower>=fit.table.df[variable].min() and upper<=fit.table.df[variable].max(),'Curve range exceeds observed support')
            rows=[]
            for point in (lower,upper):
                counter=df.copy(); counter[variable]=point
                X,_=make_design(counter,fit.args,fit.design); rows.append(X.mean().to_numpy())
            w=(rows[1]-rows[0])/(upper-lower); vectors.append(w)
            sections.append({'lower':lower,'upper':upper,'secant_slope':float(w@fit.result.params)})
        w=vectors[0] if len(vectors)==1 else vectors[0]-vectors[1]
        summary=statistical(float(w@fit.result.params),float(np.sqrt(w@fit.result.cov_params()@w)),uncertainty=fit.args['uncertainty'],n=len(fit.y),
                            kind='curve_contrast',variable=variable,ranges=ranges,sections=sections,weights=dict(zip(fit.X.columns,w)),row_ids=fit.table.df['_row_id'].tolist())
        return summary,summary

    def op_overlap(self,table,group,variables,trim=.05):
        t=self.get(table,Table); columns(t.df,[group]+variables)
        df=t.df.dropna(subset=[group]+variables); levels=sorted(df[group].astype(str).unique())
        require(2<=len(levels)<=12 and variables,'Overlap requires two to twelve groups and numeric variables')
        mask=pd.Series(True,index=df.index); ranges={}; balance={}
        for c in variables:
            q=df.groupby(group)[c].quantile([trim,1-trim]).unstack()
            lo=float(q.iloc[:,0].max()); hi=float(q.iloc[:,1].min()); require(lo<hi,'No common marginal support','unsupported_evidence')
            mask &= df[c].between(lo,hi); ranges[c]=[lo,hi]
        selected=df.loc[mask].copy()
        for c in variables:
            balance[c]={level:{'mean':float(selected.loc[selected[group].astype(str)==level,c].mean()),
                              'std':float(selected.loc[selected[group].astype(str)==level,c].std())} for level in levels}
        out,summary=self.tab(selected,t,{'overlap':{'group':group,'variables':variables,'trim':trim}})
        summary.update(support_ranges=ranges,balance=balance,group_counts=selected[group].value_counts().to_dict(),original_group_counts=df[group].value_counts().to_dict())
        return out,summary

    def op_stratified_contrast(self,table,outcome,factor,levels,strata,statistic='mean',weights='empirical',replicates=299):
        t=self.get(table,Table); columns(t.df,[outcome,factor]+strata)
        df=t.df.dropna(subset=[outcome,factor]+strata).copy(); df=df.loc[df[factor].astype(str).isin(levels)]
        groups=list(df.groupby(strata,dropna=False,sort=True)) if strata else [((),df)]
        require(1<=len(groups)<=128,'Stratification exceeds supported group count')
        cells=[]; excluded=[]
        for key,g in groups:
            pairs=[g.loc[g[factor].astype(str)==level,outcome].to_numpy(float) for level in levels]
            if all(len(a)>=2 for a in pairs): cells.append((key,g,pairs))
            else: excluded.extend(g['_row_id'].tolist())
        require(cells,'No common stratum support','unsupported_evidence')
        reference=np.array([len(g) for _,g,_ in cells],float) if weights=='empirical' else np.ones(len(cells))
        reference/=reference.sum(); estimator=np.mean if statistic=='mean' else np.median
        contrasts=np.array([estimator(pair[1])-estimator(pair[0]) for _,_,pair in cells])
        rng=np.random.default_rng(self.view['seed']); draws=[]
        for _ in range(replicates):
            differences=[estimator(rng.choice(pair[1],size=len(pair[1]),replace=True))-estimator(rng.choice(pair[0],size=len(pair[0]),replace=True)) for _,_,pair in cells]
            draws.append(float(reference@differences))
        summary=statistical(float(reference@contrasts),interval=np.quantile(draws,[.025,.975]),uncertainty='stratified_bootstrap',n=sum(len(g) for _,g,_ in cells),
                            kind='stratified_contrast',statistic=statistic,factor=factor,levels=levels,strata=strata,
                            strata_results=[{'key':clean(key),'weight':w,'contrast':c,'counts':[len(a) for a in pairs]} for w,c,(key,_,pairs) in zip(reference,contrasts,cells)],
                            excluded_unsupported_ids=excluded,row_ids=[rid for _,g,_ in cells for rid in g['_row_id']],replicates=replicates,seed=self.view['seed'])
        return summary,summary

    def op_propensity(self,table,group,features,name,alpha=1):
        t=self.get(table,Table); columns(t.df,[group]+features); df=t.df.copy()
        levels=sorted(df[group].dropna().astype(str).unique())
        require(len(levels)==2 and name not in df and name+'__weight' not in df,'Propensity requires a binary observed group and new columns')
        require(group not in features and features and set(features)<=set(self.view['predictor_allowlist']),'Invalid propensity predictors')
        require(all(pd.api.types.is_numeric_dtype(df[c]) for c in features),'Propensity predictors must be numeric')
        observed=df[group].notna(); y=(df.loc[observed,group].astype(str)==levels[1]).astype(int)
        model=make_pipeline(SimpleImputer(strategy='median'),StandardScaler(),LogisticRegression(C=1/alpha,max_iter=500,tol=1e-9,random_state=self.view['seed']))
        model.fit(df.loc[observed,features],y)
        probability=model.predict_proba(df[features])[:,1]
        df[name]=probability
        df[name+'__weight']=np.where(df[group].astype(str)==levels[1],1-probability,probability)
        df.loc[~observed,name+'__weight']=np.nan
        out,summary=self.tab(df,t,{'propensity':{'group':group,'features':features,'name':name,'alpha':alpha}})
        summary['propensity']={'group_levels':levels,'features':features,'range':[float(probability.min()),float(probability.max())],
                               'effective_n':float(df[name+'__weight'].sum()**2/np.sum(df[name+'__weight']**2))}
        summary['weighted_balance']={c:{level:float(np.average(g[c].fillna(df.loc[observed,c].median()),weights=g[name+'__weight'])) for level,g in df.loc[observed].groupby(group)} for c in features}
        return out,summary

    def op_residuals(self,model,table,name):
        fit=self.get(model,Fit); t=self.get(table,Table); df=t.df.copy()
        require(name not in df,'Residual output would overwrite data')
        needed=fit.args.get('numeric',[])+fit.args.get('categorical',[])+[p['column'] for p in fit.args.get('powers',[])]+[p['column'] for p in fit.args.get('spline',[])]+[fit.args['outcome']]
        complete=df[needed].notna().all(axis=1); X,_=make_design(df.loc[complete],fit.args,fit.design)
        df[name]=np.nan; df.loc[complete,name]=df.loc[complete,fit.args['outcome']].to_numpy(float)-fit.result.predict(X)
        return self.tab(df,t,{'residuals':{'model_design':fit.args,'name':name}})

    def op_attach_predictions(self,predictions,table,name,target=None):
        p=self.get(predictions,Predictions); t=self.get(table,Table)
        require(name not in t.df and name+'__abs_error' not in t.df,'Prediction columns must be new')
        require(set(p.df['_row_id'])==set(t.df['_row_id']),'Prediction attachment requires identical rows')
        df=t.df.merge(p.df.rename(columns={'prediction':name}),on='_row_id',validate='one_to_one',sort=False)
        if target:
            columns(df,[target]); df[name+'__abs_error']=np.abs(df[target]-df[name])
        return self.tab(df,t,{'attach_predictions':{'name':name,'target':target,'design':p.model.args,'training_ids':p.model.table.df['_row_id'].tolist()}})

    def op_crossfit(self,table,target,features,method,group,name,folds=5,**options):
        t=self.get(table,Table); df=t.df.copy(); columns(df,[target,group]+features)
        require(df[target].notna().all() and df[group].notna().all(),'Cross-fitting requires observed training outcomes and group identifiers')
        require(name not in df and name+'__abs_error' not in df and name+'__fold' not in df,'Cross-fit outputs must be new columns')
        groups=df[group].astype(str).to_numpy(); require(len(set(groups))>=folds)
        unique_groups,inv=np.unique(groups,return_inverse=True)
        counts=np.bincount(inv)
        order=sorted(range(len(unique_groups)),key=lambda i:(-int(counts[i]),i))
        fold_totals=np.zeros(folds,dtype=int); group_to_fold=np.zeros(len(unique_groups),dtype=int)
        for g in order:
            f=int(np.argmin(fold_totals)); fold_totals[f]+=int(counts[g]); group_to_fold[g]=f
        row_folds=group_to_fold[inv]
        splits=[(np.flatnonzero(row_folds!=f),np.flatnonzero(row_folds==f)) for f in range(folds)]
        predictions=np.full(len(df),np.nan); fold_ids=np.full(len(df),-1); fold_info=[]
        for fold,(training,validation) in enumerate(splits):
            train=Table(df.iloc[training].copy(),t.lineage); valid=Table(df.iloc[validation].copy(),t.lineage)
            internal=self.token+'_internal'
            self.objects[internal]=train
            try: m,_=self.op_model(internal,target,features,method,**options)
            finally: self.objects.pop(internal,None)
            predictions[validation]=m.model.predict(valid.df[features]); fold_ids[validation]=fold
            fold_info.append({'fold':fold,'training_ids':train.df['_row_id'].tolist(),'validation_ids':valid.df['_row_id'].tolist(),
                              'train_group_count':len(set(groups[training])),'validation_group_count':len(set(groups[validation]))})
        predictions=np.round(predictions,12)
        df[name]=predictions; df[name+'__abs_error']=np.abs(df[target]-predictions); df[name+'__fold']=fold_ids
        out,summary=self.tab(df,t,{'crossfit':{'target':target,'features':features,'method':method,'group':group,'name':name,'folds':folds,**options}})
        summary['crossfit']={'folds':fold_info,'method':method,'features':features,'target':target,'output':name}
        return out,summary

    def op_association(self,table,x,y,by=None,method='pearson'):
        t=self.get(table,Table); columns(t.df,[x,y]+(by or []))
        records=[]
        groups=t.df.groupby(by,dropna=False) if by else [((),t.df)]
        for key,g in groups:
            d=g[[x,y]].dropna(); require(len(d)>4,'Too few observations')
            require(len(records)<128,'Too many association groups')
            r=float(st.spearmanr(d[x],d[y]).statistic if method=='spearman' else st.pearsonr(d[x],d[y]).statistic)
            z=np.arctanh(np.clip(r,-.999999,.999999)); se=1/np.sqrt(len(d)-3)
            ci=np.tanh([z-1.96*se,z+1.96*se])
            records.append({'group':clean(key),'r':r,'interval':ci,'n':len(d)})
        summary={'kind':'association','method':method,'x':x,'y':y,'groups':records,'uncertainty':'Fisher_approximation',
                 'row_ids':t.df.dropna(subset=[x,y])['_row_id'].tolist()}
        return summary,summary

    def op_bootstrap(self,table,statistic,y,x=None,factor=None,levels=None,strata=None,cluster=None,
                     block=None,replicates=299,method='pearson',null=0,adjust_by=None):
        t=self.get(table,Table)
        cols=[y]+([x] if x else [])+([factor] if factor else [])+(strata or [])+(adjust_by or [])+([cluster] if cluster else [])
        columns(t.df,cols); df=t.df.dropna(subset=cols).copy()
        require(len(df)>=8 and not (cluster and block),'Bootstrap design unsupported')
        require(not (strata and block),'Block and stratified resampling cannot be combined')
        def stat(g):
            yy=g[y].to_numpy(float)
            if statistic=='mean': return float(np.mean(yy))
            if statistic=='difference':
                require(factor and levels and len(levels)==2)
                return float(g.loc[g[factor].astype(str)==levels[1],y].mean()-g.loc[g[factor].astype(str)==levels[0],y].mean())
            require(x is not None,'Statistic requires x')
            xx=g[x].to_numpy(float)
            if adjust_by:
                require(statistic=='slope','Within-group adjustment is supported for slopes')
                xx=xx-g.groupby(adjust_by,dropna=False)[x].transform('mean').to_numpy(float)
                yy=yy-g.groupby(adjust_by,dropna=False)[y].transform('mean').to_numpy(float)
            if statistic=='slope': return float(np.cov(xx,yy,ddof=0)[0,1]/np.var(xx))
            return float(st.spearmanr(xx,yy).statistic if method=='spearman' else np.corrcoef(xx,yy)[0,1])
        rng=np.random.default_rng(self.view['seed'])
        pools=[g.index.to_numpy() for _,g in df.groupby(strata,dropna=False)] if strata else [df.index.to_numpy()]
        groups=None
        if cluster:
            groups=[g.index.to_numpy() for _,g in df.groupby(cluster,sort=True)]; require(len(groups)>=8)
        samples=[]
        for _ in range(replicates):
            if block:
                n=len(df); starts=rng.integers(0,n,size=math.ceil(n/block)); positions=np.concatenate([(s+np.arange(block))%n for s in starts])[:n]; index=df.index.to_numpy()[positions]
            elif groups:
                index=np.concatenate([groups[i] for i in rng.integers(0,len(groups),size=len(groups))])
            else: index=np.concatenate([rng.choice(pool,size=len(pool),replace=True) for pool in pools])
            samples.append(stat(df.loc[index]))
        require(np.isfinite(samples).all(),'Bootstrap produced degenerate replicates','unsupported_evidence')
        interval=np.quantile(samples,[.025,.975])
        unit='moving_block_bootstrap' if block else 'cluster_bootstrap' if cluster else 'stratified_bootstrap' if strata else 'row_bootstrap'
        summary=statistical(stat(df),interval=interval,null=null,uncertainty=unit,n=len(df),kind='bootstrap',
                            statistic=statistic,replicates=replicates,seed=self.view['seed'],
                            monte_carlo_quantile_probability_se=float(np.sqrt(.025*.975/replicates)),
                            row_ids=df['_row_id'].tolist(),sampling={'strata':strata,'adjust_by':adjust_by,'cluster':cluster,'block':block})
        return summary,summary

    def op_model(self,table,target,features,method,alpha=1,trees=40,depth=4,quantile=.5):
        t=self.get(table,Table); columns(t.df,[target]+features)
        require(features and target not in features,'Target cannot be a feature')
        allow=self.view.get('predictor_allowlist',[])
        require(all(c in allow for c in features),'Feature is outside the public prediction schema')
        df=t.df.dropna(subset=[target]).copy()
        require(len(df)>=20,'Insufficient training observations')
        cats=[c for c in features if not pd.api.types.is_numeric_dtype(df[c])]
        nums=[c for c in features if c not in cats]
        levels=[df[c].nunique() for c in cats]
        require(all(n<=24 for n in levels) and len(nums)+sum(levels)<=MAX_COLUMNS,'Encoded feature dimensions exceed limits')
        parts=[]
        if nums: parts.append(('numeric',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),nums))
        if cats: parts.append(('categorical',make_pipeline(SimpleImputer(strategy='most_frequent'),OneHotEncoder(handle_unknown='ignore',sparse_output=False)),cats))
        pre=ColumnTransformer(parts)
        if method=='ridge': est=Ridge(alpha=alpha)
        elif method=='logistic': est=LogisticRegression(C=1/alpha,max_iter=500,random_state=self.view['seed'],class_weight='balanced')
        elif method=='forest_regressor': est=RandomForestRegressor(n_estimators=trees,max_depth=depth,min_samples_leaf=8,random_state=self.view['seed'],n_jobs=1)
        elif method=='forest_classifier': est=RandomForestClassifier(n_estimators=trees,max_depth=depth,min_samples_leaf=5,random_state=self.view['seed'],n_jobs=1,class_weight='balanced')
        else: est=QuantileRegressor(quantile=quantile,alpha=alpha,solver='highs')
        model=make_pipeline(pre,est).fit(df[features],df[target])
        args={'target':target,'features':features,'method':method,'alpha':alpha,'trees':trees,'depth':depth,'quantile':quantile}
        result=Predictor(Table(df,t.lineage),model,args)
        summary={'kind':'predictor','design':args,'n':len(df),'row_ids':df['_row_id'].tolist(),
                 'training_partitions':df['partition'].value_counts().to_dict() if 'partition' in df else None}
        return result,summary

    def deferred_forecast(self,table):
        return (self.view.get('private_test_features',False) and 'partition' in table.df
                and bool((table.df['partition']=='test').any()))

    def op_predict(self,model,table):
        m=self.get(model,Predictor); t=self.get(table,Table)
        require(len(t.df)>0,'Empty prediction population')
        deferred=self.deferred_forecast(t)
        values=np.full(len(t.df),np.nan) if deferred else m.model.predict(t.df[m.args['features']])
        df=pd.DataFrame({'_row_id':t.df['_row_id'].to_numpy(),'prediction':values})
        summary={'kind':'predictions','rows':df.to_dict('records'),'design':m.args,'training_row_ids':m.table.df['_row_id'].tolist()}
        if deferred: summary['deferred']=True
        return Predictions(df,m,t),summary

    def op_baseline(self,training,table,target,kind,by=None,column=None):
        train=self.get(training,Table); t=self.get(table,Table); columns(train.df,[target])
        y=train.df[target].dropna(); require(len(y)>0,'Baseline training outcomes unavailable')
        deferred=self.deferred_forecast(t)
        if deferred: values=np.full(len(t.df),np.nan)
        elif kind=='mean': values=np.full(len(t.df),y.mean())
        elif kind=='majority': values=np.full(len(t.df),y.mode().iloc[0])
        elif kind=='column':
            require(column in self.view['predictor_allowlist'],'Baseline must use an origin-available feature')
            columns(t.df,[column]); values=t.df[column].fillna(y.mean()).to_numpy()
        else:
            require(by and all(c in self.view['predictor_allowlist'] for c in by),'Group baseline requires allowed features')
            columns(train.df,by); columns(t.df,by)
            means=train.df.groupby(by,dropna=False)[target].mean().reset_index(name='_mean')
            values=t.df.merge(means,on=by,how='left',sort=False)['_mean'].fillna(y.mean()).to_numpy()
        args={'method':'baseline','target':target,'features':[column] if column else (by or []),'kind':kind}
        m=Predictor(train,None,args)
        df=pd.DataFrame({'_row_id':t.df['_row_id'].to_numpy(),'prediction':values})
        summary={'kind':'predictions','rows':df.to_dict('records'),'design':args,'training_row_ids':train.df['_row_id'].tolist()}
        if deferred: summary['deferred']=True
        return Predictions(df,m,t),summary

    def op_metrics(self,predictions,table,target,baseline=None,cluster=None,block=None,replicates=299):
        p=self.get(predictions,Predictions); t=self.get(table,Table)
        columns(t.df,[target]+([cluster] if cluster else []))
        joined=p.df.merge(t.df,on='_row_id',validate='one_to_one').dropna(subset=[target])
        require(len(joined)>5,'Outcomes are unavailable; hidden predictions are scored only after finalization','unsupported_evidence')
        classification=p.model.args['method'] in ('logistic','forest_classifier')
        if classification:
            labels=sorted(joined[target].unique())
            extras={'confusion':confusion_matrix(joined[target],joined['prediction'],labels=labels),'labels':labels}
        else:
            extras={}
        if baseline:
            b=self.get(baseline,Predictions); jj=joined.merge(b.df,on='_row_id',suffixes=('','_baseline'),validate='one_to_one')
            require(len(jj)==len(joined),'Paired losses require identical observations')
            joined=jj
        actual=joined[target].to_numpy(); predicted=joined['prediction'].to_numpy()
        base=joined['prediction_baseline'].to_numpy() if baseline else None
        if classification:
            def _eq(arr, label):
                return np.asarray(arr, dtype=object) == label
            def statistic(ids):
                value=np.mean([np.mean(_eq(predicted[ids][actual[ids]==c], c)) for c in labels])
                if base is not None: value-=np.mean([np.mean(_eq(base[ids][actual[ids]==c], c)) for c in labels])
                return float(value)
        else:
            loss=np.abs(actual.astype(float)-predicted.astype(float))
            extras['mae']=float(np.mean(loss))
            if base is not None:
                baseline_loss=np.abs(actual.astype(float)-base.astype(float)); extras['baseline_mae']=float(np.mean(baseline_loss)); loss=baseline_loss-loss
            def statistic(ids): return float(np.mean(loss[ids]))
        rng=np.random.default_rng(self.view['seed']); n=len(joined); draws=[]
        require(not (cluster and block),'Choose cluster or moving-block uncertainty')
        groups=[np.flatnonzero(joined[cluster].to_numpy()==g) for g in joined[cluster].unique()] if cluster else None
        if block: require(not classification,'Block classification metrics are unsupported','unsupported_evidence')
        for _ in range(replicates):
            if block:
                starts=rng.integers(0,n,size=math.ceil(n/block)); ids=np.concatenate([(s+np.arange(block))%n for s in starts])[:n]
            elif groups: ids=np.concatenate([groups[i] for i in rng.integers(0,len(groups),size=len(groups))])
            elif classification: ids=np.concatenate([rng.choice(np.flatnonzero(actual==c),size=np.sum(actual==c),replace=True) for c in labels])
            else: ids=rng.integers(0,n,size=n)
            draws.append(statistic(ids))
        unit='moving_block_bootstrap' if block else 'cluster_bootstrap' if cluster else 'class_stratified_bootstrap' if classification else 'paired_row_bootstrap' if baseline else 'row_bootstrap'
        summary=statistical(statistic(np.arange(n)),interval=np.quantile(draws,[.025,.975]),uncertainty=unit,n=n,kind='metrics',row_ids=joined['_row_id'].tolist(),
                            metric='balanced_accuracy_gain' if classification and baseline else 'balanced_accuracy' if classification else 'mae_gain' if baseline else 'mae',
                            replicates=replicates,block=block,cluster=cluster,seed=self.view['seed'],**extras)
        return summary,summary

    def op_cluster_contrast(self,table,outcome,factor,levels,strata,cluster,statistic='mean',replicates=199):
        from .temporal import cluster_contrast
        t=self.get(table,Table); columns(t.df,[outcome,factor,cluster]+strata)
        estimate,interval,extra=cluster_contrast(t.df,outcome,factor,levels,strata,cluster,statistic,replicates,self.view['seed'])
        summary=statistical(estimate,interval=interval,uncertainty='cluster_standardized_'+statistic,kind='cluster_contrast',replicates=replicates,seed=self.view['seed'],monte_carlo_quantile_probability_se=float(np.sqrt(.025*.975/replicates)),**extra)
        return summary,summary

    def op_cluster_summary(self,table,outcome,cluster,statistic='mean',replicates=199):
        from .temporal import cluster_summary
        t=self.get(table,Table); columns(t.df,[outcome,cluster])
        estimate,interval,extra=cluster_summary(t.df,outcome,cluster,statistic,replicates,self.view['seed'])
        summary=statistical(estimate,interval=interval,uncertainty='cluster_'+statistic+'_bootstrap',kind='cluster_summary',replicates=replicates,seed=self.view['seed'],monte_carlo_quantile_probability_se=float(np.sqrt(.025*.975/replicates)),**extra)
        return summary,summary

    def op_event_windows(self,table,timestamp,value,event,wet,window=6):
        from .temporal import event_windows
        t=self.get(table,Table); columns(t.df,[timestamp,value,event,wet])
        df=event_windows(t.df,timestamp,value,event,wet,window)
        return self.tab(df,t,{'event_windows':{'timestamp':timestamp,'value':value,'event':event,'wet':wet,'window':window}})

    def op_lag_correlation(self,table,timestamp,value,lag,method='pearson',block=168,replicates=199):
        from .temporal import lag_correlation
        t=self.get(table,Table); columns(t.df,[timestamp,value])
        estimate,interval,extra=lag_correlation(t.df,timestamp,value,lag,method,block,replicates,self.view['seed'])
        summary=statistical(estimate,interval=interval,uncertainty='clock_block_'+method+'_bootstrap',kind='lag_correlation',replicates=replicates,seed=self.view['seed'],monte_carlo_quantile_probability_se=float(np.sqrt(.025*.975/replicates)),**extra)
        return summary,summary

    def op_run_test(self,table,timestamp,value,threshold,strata,method='permutation',statistic='mean_run',replicates=199):
        from .temporal import run_test
        t=self.get(table,Table); columns(t.df,[timestamp,value]+strata)
        require(strata and not t.df[strata].isna().any().any(),'Null strata must be observed')
        estimate,interval,extra=run_test(t.df,timestamp,value,threshold,strata,method,statistic,replicates,self.view['seed'])
        summary=statistical(estimate,interval=interval,uncertainty='seasonal_independent_null_range',kind='run_test',replicates=replicates,seed=self.view['seed'],**extra)
        return summary,summary

    def op_bounded_contrast(self,table,value,factor,levels,strata,lower,upper):
        from .temporal import bounded_contrast
        t=self.get(table,Table); columns(t.df,[value,factor]+strata)
        estimate,interval,extra=bounded_contrast(t.df,value,factor,levels,strata,lower,upper)
        summary=statistical(estimate,interval=interval,uncertainty='assumption_identification_bounds',kind='bounded_contrast',**extra)
        return summary,summary

    def op_calendar(self,table,timestamp):
        t=self.get(table,Table); columns(t.df,[timestamp]); df=t.df.copy()
        ts=pd.to_datetime(df[timestamp]); require(ts.is_unique,'Timestamps must be unique')
        for name,val in {'year':ts.dt.year,'month':ts.dt.month,'hour':ts.dt.hour,'day_id':ts.dt.strftime('%Y-%m-%d'),
                         'season':np.where(ts.dt.month.isin([4,5,6,7,8,9]),'warm','cold')}.items():
            require(name not in df or np.array_equal(df[name].astype(str),pd.Series(val).astype(str)),'Calendar column collision')
            df[name]=val
        return self.tab(df,t,{'calendar':timestamp})

    def op_lag(self,table,timestamp,columns,periods,frequency):
        t=self.get(table,Table); globals()['columns'](t.df,[timestamp]+columns); df=t.df.copy()
        ts=pd.to_datetime(df[timestamp]); require(ts.is_unique and ts.is_monotonic_increasing,'Lags require unique chronological timestamps')
        source=df.set_index(ts)
        for c in columns:
            for lag in periods:
                name=c+'__lag'+str(lag); require(name not in df)
                wanted=ts-pd.to_timedelta(lag,unit='h' if frequency=='hour' else 'D')
                df[name]=source[c].reindex(wanted).to_numpy()
        return self.tab(df,t,{'lag':{'timestamp':timestamp,'columns':columns,'periods':periods,'frequency':frequency}})

    def op_counter(self,table,timestamp,column,name):
        t=self.get(table,Table); columns(t.df,[timestamp,column]); df=t.df.copy(); ts=pd.to_datetime(df[timestamp])
        require(ts.is_unique and ts.is_monotonic_increasing and name not in df)
        adjacent=ts.diff()==pd.Timedelta(hours=1); prev=df[column].shift(); current=df[column]
        # UCI Ir/Is count consecutive wet/snow hours. A positive run begins at 1;
        # a reset to zero is dry, never negative rain. The first/gapped row is unknown.
        df[name]=np.where(adjacent,np.where(current>0,np.where(prev>0,np.maximum(current-prev,0),current),0),np.nan)
        df[name+'__onset']=((current>0)&(prev==0)&adjacent).astype(float).where(adjacent)
        return self.tab(df,t,{'counter':{'timestamp':timestamp,'column':column,'name':name}})


def replay(public_dir,graph):
    validate(graph,GRAPH)
    session=Session(public_dir)
    require(graph['task_id']==session.view['task_id'],'Task identity mismatch')
    aliases={}; evidence={}
    for node in graph['nodes']:
        require(node['id'] not in aliases,'Repeated node ID')
        args=dict(node['args'])
        # Validate dependency types before using them as dictionary keys. Graph
        # args are otherwise intentionally open until the operation is known.
        validate(args,operation_schema(node['op']))
        for key in ('table','training','model','predictions','baseline'):
            if key in args:
                require(args[key] in aliases,'Future, cyclic or unknown dependency')
                args[key]=aliases[args[key]]
        response=session.request({**node,'args':args})
        aliases[node['id']]=response['handle']; evidence[node['id']]=response['result']
    return session,aliases,evidence

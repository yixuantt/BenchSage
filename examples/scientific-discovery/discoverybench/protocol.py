"""Strict finite JSON protocol. This module has no filesystem or execution tools."""
import json
import math
import re

MAX_BYTES = 10 * 1024 * 1024
MAX_NODES = 192
MAX_REQUESTS = 256
MAX_ROWS = 50000
MAX_CELLS = 8000000
MAX_COLUMNS = 96
MAX_NUMBER = 1e100


class Rejected(Exception):
    def __init__(self, code='invalid_submission', message='Request does not satisfy the public schema'):
        super().__init__(message)
        self.code = code


def require(ok, message='Request does not satisfy the public schema', code='invalid_submission'):
    if not ok:
        raise Rejected(code, message)


def _pairs(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, 'Duplicate JSON keys are forbidden')
        result[k] = v
    return result


def loads(text):
    require(len(text.encode('utf-8')) <= MAX_BYTES, 'Payload exceeds 10 MiB')
    try:
        result = json.loads(text, object_pairs_hook=_pairs,
                            parse_constant=lambda _: (_ for _ in ()).throw(Rejected()))
    except (ValueError, RecursionError, UnicodeError):
        raise Rejected('invalid_submission', 'Malformed JSON') from None
    def bound(x, depth=0):
        require(depth <= 20, 'JSON nesting exceeds 20 levels')
        if isinstance(x, dict):
            require(len(x) <= 256)
            for k, v in x.items():
                require(len(k) <= 128)
                bound(v, depth+1)
        elif isinstance(x, list):
            require(len(x) <= MAX_ROWS)
            for v in x: bound(v, depth+1)
        elif isinstance(x, str):
            require(len(x) <= 4096, 'String exceeds 4096 characters')
        elif isinstance(x, bool):
            pass
        elif isinstance(x, (int, float)):
            # Integer comparison is safe even when conversion to float overflows.
            require(-MAX_NUMBER <= x <= MAX_NUMBER, 'Number outside limits')
        else:
            require(x is None or isinstance(x, bool))
    bound(result)
    return result


def s(kind, **kw):
    return {'type':kind, **kw}


def obj(required=None, optional=None):
    required, optional = required or {}, optional or {}
    return s('object', properties={**required, **optional}, required=list(required), additionalProperties=False)


NAME = s('string', pattern=r'^[A-Za-z_][A-Za-z0-9_]{0,63}$', maxLength=64)
HANDLE = s('string', pattern=r'^[A-Za-z_][A-Za-z0-9_]{0,80}$', maxLength=81)
TEXT = s('string', maxLength=512)
NUMBER = s('number')
BOOL = s('boolean')
STRINGS = s('array', items=NAME, maxItems=32, uniqueItems=True)
NAMES = s('array', items=NAME, maxItems=MAX_COLUMNS, uniqueItems=True)


def enum(*values): return s('string', enum=list(values))
def integer(lo, hi): return s('integer', minimum=lo, maximum=hi)
def array(item, maximum=32, minimum=0): return s('array', items=item, maxItems=maximum, minItems=minimum)


def validate(x, schema):
    t = schema['type']
    types = {'object':dict, 'array':list, 'string':str, 'boolean':bool, 'integer':int, 'number':(int,float)}
    require(isinstance(x, types[t]) and (t not in ('integer','number') or not isinstance(x, bool)))
    if t == 'object':
        require(set(schema.get('required', [])) <= set(x), 'Required field missing')
        if not schema.get('additionalProperties', False):
            require(set(x) <= set(schema.get('properties', {})), 'Unknown field')
        for k, v in x.items():
            child = schema.get('properties', {}).get(k, schema.get('additionalProperties'))
            if isinstance(child, dict): validate(v, child)
    elif t == 'array':
        require(schema.get('minItems',0) <= len(x) <= schema.get('maxItems',50000), 'Array length outside limits')
        for v in x: validate(v, schema['items'])
        if schema.get('uniqueItems'):
            # Schemas currently mark scalar arrays unique. Canonical JSON also
            # keeps this safe if a future schema allows composite members.
            require(len({json.dumps(v, sort_keys=True, allow_nan=False) for v in x}) == len(x), 'Repeated field')
    elif t == 'string':
        require(len(x) <= schema.get('maxLength',4096))
        if 'pattern' in schema: require(re.fullmatch(schema['pattern'],x) is not None, 'Invalid identifier')
    elif t in ('number','integer'):
        require(-MAX_NUMBER <= x <= MAX_NUMBER, 'Number outside limits')
        require(schema.get('minimum',-MAX_NUMBER) <= x <= schema.get('maximum',MAX_NUMBER), 'Number outside limits')
    if 'enum' in schema: require(x in schema['enum'], 'Value outside the supported enumeration', 'unsupported_evidence')


CONDITION = obj({'column':NAME,'comparison':enum('eq','ne','lt','le','gt','ge','in','not_in','observed','missing')},
                {'value':s('object',additionalProperties=True)})
# A scalar-or-list value uses a small explicitly validated tagged union below.
CONDITION['properties']['value'] = {'anyOf':[TEXT,NUMBER,BOOL,array(s('string',maxLength=512),32),array(NUMBER,32)]}
DERIVATION = obj({'name':NAME,'kind':enum('log','log1p','ratio','product','sum','difference','power','center','scale',
                                       'indicator','missing','clip','bin','absolute','fill') , 'columns':array(NAME,4,1)},
                 {'value':NUMBER,'level':TEXT,'by':STRINGS,'breaks':array(NUMBER,12), 'upper':NUMBER})
TERMS = {'numeric':NAMES, 'categorical':STRINGS,
         'interactions':array(array(NAME,2,2),16), 'powers':array(obj({'column':NAME,'degree':integer(2,3)}),12),
         'spline':array(obj({'column':NAME,'df':integer(3,6)}),4)}
FIT_OPTIONS = {'covariance':enum('HC3','cluster','HAC','classical'), 'cluster':NAME,
               'lags':integer(1,168), 'intercept':BOOL,'weight':NAME}
SCHEMAS = {
    'load':obj({'view':enum('observations')}),
    'inspect':obj({'table':HANDLE}, {'columns':NAMES,'by':STRINGS,'limit':integer(0,20)}),
    'filter':obj({'table':HANDLE,'conditions':array(CONDITION,16,1)}),
    'derive':obj({'table':HANDLE,'columns':array(DERIVATION,24,1)}),
    'aggregate':obj({'table':HANDLE,'by':STRINGS,'measures':array(obj({'column':NAME,'statistic':enum('mean','median','sum','count','std','min','max','missing_fraction'), 'name':NAME}),32,1)}, {'min_count':integer(1,168)}),
    'deduplicate':obj({'table':HANDLE,'columns':NAMES}),
    'fit':obj({'table':HANDLE,'outcome':NAME}, {**TERMS, **FIT_OPTIONS,'method':enum('ols','huber')}),
    'contrast':obj({'model':HANDLE,'weights':s('object',additionalProperties=NUMBER)}, {'null':NUMBER}),
    'standardize':obj({'model':HANDLE,'table':HANDLE,'factor':NAME,'levels':array(TEXT,24,2)}),
    'curve':obj({'model':HANDLE,'table':HANDLE,'variable':NAME,'ranges':array(array(NUMBER,2,2),2,1)}),
    'overlap':obj({'table':HANDLE,'group':NAME,'variables':STRINGS}, {'trim':s('number',minimum=0,maximum=.2)}),
    'stratified_contrast':obj({'table':HANDLE,'outcome':NAME,'factor':NAME,'levels':array(TEXT,2,2),'strata':STRINGS},
                            {'statistic':enum('mean','median'),'weights':enum('empirical','equal'),'replicates':integer(99,499)}),
    'propensity':obj({'table':HANDLE,'group':NAME,'features':NAMES,'name':NAME}, {'alpha':s('number',minimum=.0001,maximum=1000)}),
    'residuals':obj({'model':HANDLE,'table':HANDLE,'name':NAME}),
    'attach_predictions':obj({'predictions':HANDLE,'table':HANDLE,'name':NAME},{'target':NAME}),
    'crossfit':obj({'table':HANDLE,'target':NAME,'features':NAMES,'method':enum('ridge','forest_regressor','quantile'),'group':NAME,'name':NAME},
                   {'folds':integer(3,5),'alpha':s('number',minimum=.0001,maximum=1000),'trees':integer(10,80),'depth':integer(2,6),'quantile':s('number',minimum=.05,maximum=.95)}),
    'association':obj({'table':HANDLE,'x':NAME,'y':NAME}, {'by':STRINGS,'method':enum('pearson','spearman')}),
    'bootstrap':obj({'table':HANDLE,'statistic':enum('slope','mean','difference','correlation'),'y':NAME},
                    {'x':NAME,'factor':NAME,'levels':array(TEXT,2,2),'strata':STRINGS,'adjust_by':STRINGS,'cluster':NAME,
                     'block':integer(2,168),'replicates':integer(99,499),'method':enum('pearson','spearman'),'null':NUMBER}),
    'model':obj({'table':HANDLE,'target':NAME,'features':NAMES,'method':enum('ridge','logistic','forest_regressor','forest_classifier','quantile')},
                {'alpha':s('number',minimum=0.0001,maximum=1000),'trees':integer(10,80),'depth':integer(2,6),'quantile':s('number',minimum=0.05,maximum=0.95)}),
    'predict':obj({'model':HANDLE,'table':HANDLE}),
    'baseline':obj({'training':HANDLE,'table':HANDLE,'target':NAME,'kind':enum('mean','majority','group_mean','column')}, {'by':STRINGS,'column':NAME}),
    'metrics':obj({'predictions':HANDLE,'table':HANDLE,'target':NAME}, {'baseline':HANDLE,'cluster':NAME,'block':integer(2,30),'replicates':integer(99,499)}),
    'calendar':obj({'table':HANDLE,'timestamp':NAME}),
    'lag':obj({'table':HANDLE,'timestamp':NAME,'columns':NAMES,'periods':array(integer(1,168),12,1),'frequency':enum('hour','day')}),
    'cluster_contrast':obj({'table':HANDLE,'outcome':NAME,'factor':NAME,'levels':array(TEXT,2,2),'strata':STRINGS,'cluster':NAME}, {'statistic':enum('mean','median'),'replicates':integer(99,499)}),
    'cluster_summary':obj({'table':HANDLE,'outcome':NAME,'cluster':NAME}, {'statistic':enum('mean','median'),'replicates':integer(99,499)}),
    'event_windows':obj({'table':HANDLE,'timestamp':NAME,'value':NAME,'event':NAME,'wet':NAME}, {'window':integer(2,24)}),
    'lag_correlation':obj({'table':HANDLE,'timestamp':NAME,'value':NAME,'lag':integer(1,168)}, {'method':enum('pearson','spearman'),'block':integer(24,168),'replicates':integer(99,499)}),
    'run_test':obj({'table':HANDLE,'timestamp':NAME,'value':NAME,'threshold':NUMBER,'strata':STRINGS}, {'method':enum('permutation','bernoulli'),'statistic':enum('mean_run','long_fraction','hours'),'replicates':integer(99,499)}),
    'bounded_contrast':obj({'table':HANDLE,'value':NAME,'factor':NAME,'levels':array(TEXT,2,2),'strata':STRINGS,'lower':NUMBER,'upper':NUMBER}),
    'counter':obj({'table':HANDLE,'timestamp':NAME,'column':NAME,'name':NAME}),
}

_validate = validate
def validate(x, schema):
    if 'anyOf' in schema:
        accepted=0
        for branch in schema['anyOf']:
            try: _validate(x,branch); accepted+=1
            except Rejected: pass
        require(accepted>=1,'Unsupported comparison literal')
        return
    return _validate(x, schema)

REQUEST = obj({'id':NAME,'op':NAME,'args':s('object',additionalProperties=True)})
NODE = REQUEST
CLAIM = obj({'id':NAME,'evidence':NAME,'estimate':NUMBER,'interval':array(NUMBER,2,2),
             'category':enum('supported','opposed','inconclusive'),'units':TEXT,'population':TEXT,
             'interpretation':enum('observational','predictive'),'uncertainty':TEXT}, {'null':NUMBER})
GRAPH = obj({'version':enum('1.0'),'task_id':NAME,'nodes':array(NODE,MAX_NODES), 'claims':array(CLAIM,48)},
            {'note':s('string',maxLength=4096),'audits':array(obj({'id':NAME,'predictions':NAME},{'baseline':NAME,'center':NAME}),16)})


def operation_schema(op):
    require(op in SCHEMAS, 'Operation is not supported', 'unsupported_evidence')
    return SCHEMAS[op]


def tools():
    return {'version':'1.0','operations':SCHEMAS,'request':REQUEST,'graph':GRAPH,
            'limits':{'nodes':MAX_NODES,'requests':MAX_REQUESTS,'rows':MAX_ROWS,'design_columns':MAX_COLUMNS,
                      'cells':MAX_CELLS,'payload_bytes':MAX_BYTES,'compute_seconds':120}}

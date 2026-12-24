"""Private design lineage and joint-functional audits, independent of node IDs."""
import numpy as np

from .engine import Fit, Table, digest
from .independent import design_matrix, least_squares, huber


def column_sources(table, session):
    """Reconstruct column dependencies from trusted table-operation lineage.

    Filters/support selections retain columns; derivations include grouping
    columns. Unknown added columns conservatively depend on every source field.
    This is deliberately separate from comparing observed numerical values.
    """
    lineages = {digest(v.lineage): v.lineage for v in session.objects.values() if isinstance(v, Table)}
    cache = {}
    unknown = set(session.raw.columns)

    def resolve(lineage):
        key = digest(lineage)
        if key in cache:
            return cache[key]
        op = lineage.get('operation') or {}
        parent = lineages.get(lineage.get('parent'))
        if 'load' in op:
            result = {c: {c} for c in lineage['columns']}
        else:
            previous = resolve(parent) if parent is not None else {}
            result = {c: previous.get(c, unknown).copy() for c in lineage['columns']}
            for d in op.get('derive', []):
                result[d['name']] = set().union(*(result.get(c, unknown) for c in d['columns'] + d.get('by', [])))
            if 'propensity' in op:
                a = op['propensity']
                deps = set().union(*(result.get(c, unknown) for c in a['features'] + [a['group']]))
                result[a['name']] = deps
                result[a['name'] + '__weight'] = deps
        cache[key] = result
        return result

    return resolve(table.lineage)


def curve_population(item):
    """The curve reference frame must retain its fitted design/population."""
    fit = item['fit']
    table = item['session'].objects[item['aliases'][item['args']['table']]]
    if not isinstance(table, Table):
        return False
    a = fit.args
    cols = set(a.get('numeric', []) + a.get('categorical', []) +
               [p['column'] for p in a.get('powers', []) + a.get('spline', [])])
    d = table.df.dropna(subset=list(cols)).set_index('_row_id')
    f = fit.table.df.set_index('_row_id')
    # A public table may include missing outcomes excluded by fitting. Use the
    # exact fit row population when the outcome is also present in that table.
    if a['outcome'] in d:
        d = d.loc[d[a['outcome']].notna()]
    if set(d.index) != set(f.index):
        return False
    from .ecology_rules import same
    return all(same(d.loc[f.index, c], f[c]) for c in cols)


def equivalent_fit(anchor, other):
    """Return the basis map X_other = X_anchor T for an equivalent fit.

    Compare source rows, outcome, estimator, uncertainty, design span, fitted
    functional and covariance. Aliases, term order and node identity are free.
    No n-by-n prediction-covariance matrix is allocated.
    """
    if not isinstance(anchor, Fit) or not isinstance(other, Fit):
        return None
    a = anchor.table.df.set_index('_row_id')
    b = other.table.df.set_index('_row_id')
    if set(a.index) != set(b.index) or anchor.X.shape[1] != other.X.shape[1]:
        return None
    from .ecology_rules import same
    if not same(a[anchor.args['outcome']], b.loc[a.index, other.args['outcome']]):
        return None
    for key, default in [('method', 'ols'), ('covariance', 'HC3'), ('lags', 24)]:
        if anchor.args.get(key, default) != other.args.get(key, default):
            return None
    for key in ('weight', 'cluster'):
        ca, cb = anchor.args.get(key), other.args.get(key)
        if (ca is None) != (cb is None) or (ca is not None and not same(a[ca], b.loc[a.index, cb])):
            return None
    X = anchor.X.to_numpy()
    Y = other.X.set_axis(other.table.df['_row_id']).loc[a.index].to_numpy()
    T = np.linalg.lstsq(X, Y, rcond=None)[0]
    if not same(X @ T, Y):
        return None
    if not same(np.asarray(anchor.result.params), T @ np.asarray(other.result.params)):
        return None
    if not same(np.asarray(anchor.result.cov_params()), T @ np.asarray(other.result.cov_params()) @ T.T):
        return None
    return T


def joint_difference(left, right, difference, evidence):
    """Verify left-right as one joint contrast under one equivalent model.

    Independent design/covariance reconstruction checks the difference including
    the cross-covariance, rather than adding two marginal variances.
    """
    items = [left, right, difference]
    if any(i is None or not isinstance(i['fit'], Fit) for i in items):
        return False
    anchor = left['fit']
    vectors = []
    from .ecology_rules import same
    for item in items:
        fit = item['fit']
        T = equivalent_fit(anchor, fit)
        ev = evidence[item['node']['id']]
        if T is None or 'weights' not in ev:
            return False
        w = np.array([ev['weights'].get(c, 0) for c in fit.X])
        vectors.append(np.linalg.solve(T.T, w))
    w = vectors[0] - vectors[1]
    if not same(w, vectors[2]):
        return False
    X, names = design_matrix(anchor.table.df, anchor.args)
    if names != list(anchor.X):
        return False
    y = anchor.y.to_numpy()
    if 'weight' in anchor.args:
        root = np.sqrt(anchor.table.df[anchor.args['weight']].to_numpy(float))
        X = X * root[:, None]
        y = y * root
    groups = anchor.table.df[anchor.args['cluster']].astype(str).to_numpy() if 'cluster' in anchor.args else None
    beta, cov = (huber(X, y) if anchor.args.get('method') == 'huber' else
                 least_squares(X, y, anchor.args.get('covariance', 'HC3'), groups, anchor.args.get('lags', 24)))
    estimate = float(w @ beta)
    se = float(np.sqrt(max(0, w @ cov @ w)))
    le, re, de = [evidence[i['node']['id']] for i in items]
    from .grading import close
    return (same(le['estimate'] - re['estimate'], de['estimate']) and
            close(de['estimate'], estimate) and
            close(de['interval'], [estimate - 1.959963984540054 * se, estimate + 1.959963984540054 * se]))

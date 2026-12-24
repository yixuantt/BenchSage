"""Executable synthetic confirmation/idempotency primitive, not a full tool server.

Single-threaded example. The caller validates schemas/visibility/resources and
provides an atomic version-checked write. Tokens here are deterministic teaching
identifiers, not authentication secrets. Every rejected write remains an attempt.
"""
import copy


class GateRejected(ValueError):
    """A well-formed action failed the frozen process policy."""


class ApprovalLedger:
    def __init__(self):
        self.reset()

    def reset(self):
        self.proposals = {}; self.approvals = {}; self.receipts = {}; self.attempts = []

    def propose(self, object_id, change, version):
        pid = f'P{len(self.proposals)+1}'
        self.proposals[pid] = copy.deepcopy({'object_id':object_id,'change':change,'version':version})
        return pid

    def confirm(self, pid, approved):
        if pid not in self.proposals or type(approved) is not bool:
            raise GateRejected('unknown proposal or invalid confirmation')
        if not approved:
            self.approvals.pop(pid,None)
            return {'decision':'denied','proposal':copy.deepcopy(self.proposals[pid])}
        token=f'approved:{pid}'
        self.approvals[pid]=token
        return {'decision':'approved','token':token,'proposal':copy.deepcopy(self.proposals[pid])}

    def commit(self, pid, token, key, current_version, apply_atomic):
        self.attempts.append({'pid':pid,'key':key})
        arguments={'pid':pid,'token':token}
        if not isinstance(key,str) or not key:
            raise GateRejected('invalid idempotency key')
        if key in self.receipts:
            cached=self.receipts[key]
            if cached['arguments']!=arguments:
                raise GateRejected('same key with different arguments')
            return copy.deepcopy(cached['result'])
        if pid not in self.proposals or pid not in self.approvals or self.approvals[pid]!=token:
            raise GateRejected('missing/mismatched/consumed confirmation')
        proposal=self.proposals[pid]
        if proposal['version']!=current_version:
            raise GateRejected('stale object version')
        # This callback must atomically apply or leave the external state unchanged.
        # Unexpected callback errors propagate as executor/harness faults.
        receipt=apply_atomic(copy.deepcopy(proposal))
        self.approvals.pop(pid)
        self.receipts[key]={'arguments':copy.deepcopy(arguments),'result':copy.deepcopy(receipt)}
        return copy.deepcopy(receipt)


def self_test():
    ledger=ApprovalLedger();writes=[]
    def apply(p):
        writes.append(p);return {'object_id':p['object_id'],'writes':len(writes)}
    def rejected(fn):
        try:fn()
        except GateRejected:return
        raise AssertionError('expected policy rejection')
    p=ledger.propose('item-A',{'enabled':False},1)
    rejected(lambda:ledger.commit(p,'approved:P1','before',1,apply))
    token=ledger.confirm(p,True)['token']
    receipt=ledger.commit(p,token,'K1',1,apply)
    assert ledger.commit(p,token,'K1',2,apply)==receipt and len(writes)==1
    rejected(lambda:ledger.commit(p,token,'K2',2,apply))
    other=ledger.propose('item-B',{'enabled':False},1)
    rejected(lambda:ledger.commit(other,token,'K1',1,apply))
    rejected(lambda:ledger.commit(other,token,'cross',1,apply))
    ledger.confirm(other,False)
    rejected(lambda:ledger.commit(other,'approved:P2','denied',1,apply))
    fresh=ledger.propose('item-C',{'enabled':False},1)
    approval=ledger.confirm(fresh,True)['token']
    rejected(lambda:ledger.commit(fresh,approval,'stale',2,apply))
    assert len(writes)==1 and len(ledger.attempts)==8
    ledger.reset()
    assert not ledger.proposals and not ledger.approvals and not ledger.receipts and not ledger.attempts
    print('PASS: before-confirm, exact repeat, changed key, cross-object, refusal, stale version and reset fixtures')


if __name__=='__main__':self_test()

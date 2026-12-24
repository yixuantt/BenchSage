"""Small public graph helper; it only constructs typed JSON, never executes it."""
from .protocol import validate,GRAPH,operation_schema


class Analysis:
    def __init__(self,task_id):
        self.graph={'version':'1.0','task_id':task_id,'nodes':[],'claims':[]}

    def add(self,node_id,operation,**arguments):
        validate(arguments,operation_schema(operation))
        self.graph['nodes'].append({'id':node_id,'op':operation,'args':arguments})
        validate(self.graph,GRAPH)
        return node_id

    def claim(self,claim_id,evidence,computed,units,population,interpretation='observational'):
        # The caller copies a computed scalar result from exploration, not a gold
        # answer. Production grading recomputes and checks every asserted value.
        self.graph['claims'].append({'id':claim_id,'evidence':evidence,'estimate':computed['estimate'],
              'interval':computed['interval'],'category':computed['category'],'null':computed['null'],
              'uncertainty':computed['uncertainty'],'units':units,'population':population,'interpretation':interpretation})
        validate(self.graph,GRAPH)
        return self.graph

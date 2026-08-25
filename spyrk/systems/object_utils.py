#for queing objects to be killed
class KillQue:
    def __init__(self):
        self.objects_qued = {}

    def que_object(self, object:object, **kwargs):
        self.objects_qued[object] = kwargs

    def empty_que(self):
        for object, kwargs in self.objects_qued.items():
            object.kill(**kwargs)
        self.objects_qued.clear()

    def clear(self):
        self.objects_qued.clear()
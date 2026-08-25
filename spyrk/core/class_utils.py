#class handling utils

def delete_attribute(self:object, attribute:str):
    if attribute in self.__dict__:
        del self.__dict__[attribute]
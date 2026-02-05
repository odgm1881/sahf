from typing import Callable
from dataclasses import dataclass
from collections import namedtuple


KeyRoute = namedtuple("KeyRoute", ["url", "method"])


@dataclass(eq=False, repr=False)
class Router:
    url: str
    method: str
    endpoint: Callable


    def __repr__(self):
        url, method = self.url, self.method

        return f"Router({url=}, {method=})"

    def __eq__(self, other):
        if not isinstance(other, Router): 
            return False
        
        return other.url == self.url and other.method == self.method


class Routers:
    def __init__(self, lst: list[Router]):
        self.routers = {KeyRoute(route.url, route.method): route for route in lst}

    def __getitem__(self, key_route: KeyRoute):
        return self.routers.get(key_route, None)

    def __contains__(self, key_route: KeyRoute):
        return key_route in self.routers
    
    def __repr__(self):
        string = "Routers(\n"
        for route in self.routers.values():
            string += f"  {route},\n"
        string += ")"

        return string
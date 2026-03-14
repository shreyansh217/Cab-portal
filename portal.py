from typing import Dict, List, Optional, Tuple
from datetime import datetime

from models import Cab, CabState, City

class CabManagementPortal:
    def __init__(self):
        self.cabs: Dict[str, Cab] = {}
        self.cities: Dict[str, City] = {}
        self.bds: List[Tuple[str, datetime]] = []

    def register_cab(self, cid: str, t: datetime) -> bool:
        if cid in self.cabs:
            return False
            
        c = Cab(cid)
        c.set_state(CabState.IDLE, None, t)
        self.cabs[cid] = c
        return True

    def onboard_city(self, ctid: str, n: str) -> bool:
        if ctid in self.cities:
            return False
        self.cities[ctid] = City(ctid, n)
        return True

    def initialize_snapshot(self, snp: List[Tuple[str, CabState, Optional[str]]], t: datetime):
        for cid, s, ctid in snp:
            c = Cab(cid, s, ctid)
            self.cabs[cid] = c
            c.set_state(s, ctid, t)
            
    def change_cab_city(self, cid: str, nctid: str, t: datetime) -> bool:
        if cid not in self.cabs:
            return False
            
        c = self.cabs[cid]
        if c.state == CabState.ON_TRIP:
            return False
            
        c.set_state(CabState.IDLE, nctid, t)
        return True

    def change_cab_state(self, cid: str, ns: CabState, ctid: Optional[str], t: datetime) -> bool:
        if cid not in self.cabs:
            return False

        c = self.cabs[cid]
        if ns == CabState.ON_TRIP:
            c.set_state(CabState.ON_TRIP, None, t)
        elif ns == CabState.IDLE:
            if not ctid:
                return False
            c.set_state(CabState.IDLE, ctid, t)
        return True

    def _rec_bd(self, ctid: str, bt: datetime):
        self.bds.append((ctid, bt))

    def book_cab(self, ctid: str, t: datetime) -> Optional[str]:
        self._rec_bd(ctid, t)
        
        ac = [c for c in self.cabs.values() if c.state == CabState.IDLE and c.city_id == ctid]
        
        if not ac:
            return None

        ac.sort(key=lambda c: c.get_idle_duration_until(t), reverse=True)
        sc = ac[0]

        sc.set_state(CabState.ON_TRIP, None, t)
        return sc.cab_id
    
    def get_cab_idle_time(self, cid: str, st: datetime, et: datetime) -> float:
        if cid not in self.cabs:
            return 0.0
            
        c = self.cabs[cid]
        ti = 0.0
        
        for r in c.history:
            if r.state == CabState.IDLE:
                rs = r.start_time if r.start_time > st else st
                ret = r.end_time if r.end_time else et
                re = ret if ret < et else et
                
                if re > rs:
                    d = re - rs
                    ti += d.total_seconds()
                    
        return ti

    def get_cab_history(self, cid: str) -> List[Tuple[CabState, Optional[str], datetime]]:
        if cid not in self.cabs:
            return []
        c = self.cabs[cid]
        return [(r.state, r.city_id, r.start_time) for r in c.history]

    def get_high_demand_cities(self) -> List[str]:
        if not self.bds:
            return []
            
        cnt: Dict[str, int] = {}
        for ctid, _ in self.bds:
            cnt[ctid] = cnt.get(ctid, 0) + 1
            
        mr = max(cnt.values())
        return [c for c, count in cnt.items() if count == mr]

    def get_peak_demand_times(self) -> List[int]:
        if not self.bds:
            return []
            
        hr: Dict[int, int] = {}
        for _, rt in self.bds:
            h = rt.hour
            hr[h] = hr.get(h, 0) + 1
            
        mr = max(hr.values())
        return [hr for hr, count in hr.items() if count == mr]

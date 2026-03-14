from enum import Enum
from typing import Optional, List
from datetime import datetime

class CabState(Enum):
    IDLE = "IDLE"
    ON_TRIP = "ON_TRIP"

class City:
    def __init__(self, cid: str, n: str):
        self.city_id = cid
        self.name = n

class CabHistoryRecord:
    def __init__(self, s: CabState, cid: Optional[str], dcid: Optional[str], st: datetime):
        self.state = s
        self.city_id = cid
        self.destination_city_id = dcid
        self.start_time = st
        self.end_time: Optional[datetime] = None

    def get_duration(self) -> float:
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0

class Cab:
    def __init__(self, cid: str, ins: CabState = CabState.IDLE, inci: Optional[str] = None, indci: Optional[str] = None):
        self.cab_id = cid
        self.state: CabState = ins
        self.city_id: Optional[str] = inci
        self.destination_city_id: Optional[str] = indci
        self.history: List[CabHistoryRecord] = []
        
    def _cls_cur(self, ct: datetime):
        if self.history and self.history[-1].end_time is None:
            self.history[-1].end_time = ct

    def set_state(self, s: CabState, cid: Optional[str], dcid: Optional[str], ct: datetime):
        self._cls_cur(ct)
        self.state = s
        self.city_id = cid
        self.destination_city_id = dcid
        self.history.append(CabHistoryRecord(s, cid, dcid, ct))
        
    def get_idle_duration_until(self, ct: datetime) -> float:
        if self.state != CabState.IDLE:
            return 0.0
        
        if self.history and self.history[-1].state == CabState.IDLE:
            return (ct - self.history[-1].start_time).total_seconds()
        
        return 0.0

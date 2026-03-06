from __future__ import annotations

from email.mime import text
import time
from typing import Optional
from src.phase8.reasoner_adapter import ReasonerAdapter

from enum import Enum, auto


class KernelState(Enum):
    BOOT = auto()
    RECOVERY = auto()
    IDLE = auto()
    RESPOND = auto()
    MAINT = auto()
    DEGRADED = auto()
    READ_ONLY = auto()
    SHUTDOWN = auto()



class Kernel:
    """
    Phase7 최소 커널 스켈레톤
    - Tick: 10ms 고정
    - 아직 이벤트/상태머신 없음
    """

    TICK_INTERVAL = 0.01  # 10ms

    def _tick(self) -> None:
        start = time.perf_counter()
        while True:
            now = time.perf_counter()
            if now - start >= self.TICK_INTERVAL:
                break
    def __init__(self, reasoner_adapter: Optional[ReasonerAdapter] = None) -> None:
        self.state = KernelState.BOOT
        self.input_q: list[str] = []
        self.goal_q: list[str] = []
        self.maint_q: list[str] = []
        self.current: str | None = None
        self.last_answer: str | None = None
        self.gov_q: list[str] = []
        self._reasoner_adapter = reasoner_adapter

        # Phase8: user-query channel (기존 submit()와 분리)
        self.user_q: list[tuple[int, str]] = []
        self._next_qid: int = 1
        self._answers: dict[int, str] = {}


    def step(self) -> None:
        if self.state == KernelState.BOOT:
            self.state = KernelState.RECOVERY
            return

        if self.state == KernelState.RECOVERY:
            self.state = KernelState.IDLE
            return

        if self.state == KernelState.IDLE:
            if self.gov_q:
                self.state = KernelState.RESPOND
            elif self.user_q:
                self.state = KernelState.RESPOND
            elif self.input_q:
                self.state = KernelState.RESPOND
            elif self.goal_q:
                self.state = KernelState.RESPOND
            elif self.maint_q:
                self.state = KernelState.MAINT
            else:
                self.state = KernelState.IDLE
            return


        if self.state == KernelState.RESPOND:
            # 우선순위: input -> goal
            if self.current is None:
                if self.gov_q:
                    self.current = self.gov_q.pop(0)
                elif self.user_q:
                    qid, text = self.user_q.pop(0)
                    # 내부 표식: user query는 current에 튜플로 보관
                    self.current = (qid, text)  # type: ignore[assignment]
                elif self.input_q:
                    self.current = self.input_q.pop(0)
                elif self.goal_q:
                    self.current = self.goal_q.pop(0)

            # placeholder 응답
            if self.current is not None:
                # Phase8 user_q 경로
                if isinstance(self.current, tuple):
                    qid, text = self.current
                    if self._reasoner_adapter is None:
                        ans = f"OK:{text}"
                    else:
                        r = self._reasoner_adapter.ask(text)
                        ans = r.answer
                    self._answers[int(qid)] = ans
                    self.last_answer = ans
                    self.current = None
                else:
                    # 기존 Phase7 경로 유지
                    self.last_answer = f"OK:{self.current}"
                    self.current = None

            self.state = KernelState.IDLE
            return

        if self.state == KernelState.MAINT:
            if self.maint_q:
                _ = self.maint_q.pop(0)
            self.state = KernelState.IDLE
            return
         
    def submit(self, text: str) -> None:
        self.input_q.append(text)

    def submit_goal(self, text: str) -> None:
        self.goal_q.append(text)

    def submit_governance(self, text: str) -> None:
        self.gov_q.append(text)

    def submit_user_query(self, text: str) -> int:
        qid = self._next_qid
        self._next_qid += 1
        self.user_q.append((qid, text))
        return qid

    def try_pop_answer(self, qid: int) -> str | None:
        return self._answers.pop(qid, None)




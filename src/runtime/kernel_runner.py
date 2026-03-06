from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Optional

from src.phase7.kernel import Kernel


@dataclass(frozen=True)
class RunnerAnswer:
    status: str  # "OK" | "TIMEOUT"
    answer: str


class KernelRunner:
    """
    - Kernel을 백그라운드 스레드에서 step()으로 구동
    - /ask 등 외부 진입점은 submit_user_query + wait_answer 로만 통신
    """

    def __init__(self, kernel: Kernel) -> None:
        self.kernel = kernel
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        if self._thread is not None:
            return
        t = threading.Thread(target=self._loop, daemon=True)
        self._thread = t
        t.start()

    def stop(self) -> None:
        self._stop.set()
        t = self._thread
        if t is not None:
            t.join(timeout=1.0)

    def _loop(self) -> None:
        # Phase7 tick invariance를 존중(10ms 기준)하되,
        # step() 자체는 결정론적으로 수행되도록 kernel 내부 로직만 사용.
        while not self._stop.is_set():
            self.kernel.step()
            time.sleep(self.kernel.TICK_INTERVAL)

    def ask(self, question: str, *, timeout_ms: int = 2000) -> RunnerAnswer:
        qid = self.kernel.submit_user_query(question)
        deadline = time.perf_counter() + (timeout_ms / 1000.0)

        while time.perf_counter() < deadline:
            self.kernel.step()
            ans = self.kernel.try_pop_answer(qid)
            if ans is not None:
                return RunnerAnswer(status="OK", answer=ans)
            # busy loop 완화
            time.sleep(0.001)

        return RunnerAnswer(status="TIMEOUT", answer="")

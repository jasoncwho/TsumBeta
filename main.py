import threading, queue, time, cv2, numpy as np
from ppadb.client import Client as AdbClient
from scanner import TsumScanner
from planner import PathPlanner
from executor import SwipeExecutor
from skill_monitor import SkillMonitor

class MickeyUniversalBot:
    def __init__(self):
        self.target_colors = ["yellow", "blue", "purple", "green", "pink"]
        self.swipe_queue = queue.Queue(maxsize=10)
        self.scanner = TsumScanner()
        self.planner = PathPlanner(max_dist=151)
        self.device = AdbClient(port=5037).device("emulator-5554")
        self.executor = SwipeExecutor("emulator-5554")
        self.skill_monitor = SkillMonitor()
        
        self.skill_triggered_time = 0
        self.is_boosted = False 
        
        threading.Thread(target=self._worker, daemon=True).start()
        threading.Thread(target=self._skill_worker, daemon=True).start()

    def _worker(self):
        while True:
            chain, name = self.swipe_queue.get()
            self.executor.fast_swipe(chain, name)
            self.swipe_queue.task_done()

    def _skill_worker(self):
        while True:
            screen = self.device.screencap()
            if screen:
                frame = cv2.imdecode(np.frombuffer(screen, np.uint8), cv2.IMREAD_COLOR)
                action = self.skill_monitor.check_buttons(frame)
                
                if action:
                    if action == "START":
                        print("🎮 [SkillMonitor] Starting Game!")
                        self.executor.tap(450, 1100)
                    elif action == "SKILL":
                        if not self.is_boosted:
                            self.skill_triggered_time = time.time()
                            print(f"⚡ [SkillMonitor] Skill Triggered! Starting boost at {time.strftime('%H:%M:%S')}.")
                        else:
                            print(f"⚡ [SkillMonitor] Skill Triggered! (Boost active).")
                        
                        with self.swipe_queue.mutex:
                            self.swipe_queue.queue.clear()
                            print("🧹 [Queue] Swipe queue cleared.")
                        self.executor.tap(100, 1100)
                    
                    time.sleep(0.1) 
            time.sleep(0.1)

    def run(self):
        print("🚀 Bot Running with Priority-based Skill & Start Control")
        while True:

            elapsed = time.time() - self.skill_triggered_time
            if 0 < elapsed < 12:
                if not self.is_boosted:
                    print(f"📈 [Status] Entering Boost Mode (max_dist=210).")
                    self.is_boosted = True
                self.planner.max_dist = 210
            else:
                if self.is_boosted:
                    print(f"📉 [Status] Boost expired (max_dist=151).")
                    self.is_boosted = False
                self.planner.max_dist = 151
            
            screen = self.device.screencap()
            if not screen: continue
            frame = cv2.imdecode(np.frombuffer(screen, np.uint8), cv2.IMREAD_COLOR)
            results = []
            
            def task(name):
                data = self.scanner.load_tsum_data(name)
                pts = self.scanner.scan_roi(frame, data)
                results.append((name, pts))
            
            threads = [threading.Thread(target=task, args=(n,)) for n in self.target_colors]
            for t in threads: t.start()
            for t in threads: t.join()

            for name, pts in results:
                if len(pts) >= 3:
                    for chain in self.planner.build_multiple_chains(pts):
                        try: self.swipe_queue.put_nowait((chain, name))
                        except: pass
            time.sleep(0.1)

if __name__ == "__main__":
    MickeyUniversalBot().run()
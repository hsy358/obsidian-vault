"""OR-Tools CP-SAT 端到端验证：多 Agent 任务分配 + 真并发容量约束 + 依赖 + 最小化 makespan。

修正版：并发约束用 AddCumulative（真区间），不是占位。
对应德勤场景：交付项目里的「多 Agent 并行执行 + 依赖排序 + 负载均衡」调度内核。
"""
from ortools.sat.python import cp_model

AGENTS = ['A', 'B', 'C', 'D']
TASKS = list(range(8))
DUR = {0: 10, 1: 20, 2: 15, 3: 30, 4: 12, 5: 25, 6: 18, 7: 8}
SKILL = {0: 'py', 1: 'py', 2: 'doc', 3: 'cv', 4: 'doc', 5: 'cv', 6: 'py', 7: 'doc'}
CAP = {'A': 1, 'B': 2, 'C': 1, 'D': 1}
ABLE = {'py': ['A', 'B'], 'doc': ['B', 'C', 'D'], 'cv': ['A', 'B']}
DEPS = {1: [0], 2: [1], 5: [3], 7: [6]}
H = 120


def build():
    m = cp_model.CpModel()
    x, start, end, iv = {}, {}, {}, {}
    for t in TASKS:
        start[t] = m.NewIntVar(0, H, f'start_{t}')
        end[t] = m.NewIntVar(0, H, f'end_{t}')
        for a in AGENTS:
            x[t, a] = m.NewBoolVar(f'x_{t}_{a}')
            # 可选区间：选中则占用 [start,end)，否则为固定空区间
            iv[t, a] = m.new_optional_interval_var(start[t], DUR[t], end[t], x[t, a], f'iv_{t}_{a}')
        m.AddExactlyOne([x[t, a] for a in AGENTS])
        for a in AGENTS:
            if a not in ABLE[SKILL[t]]:
                m.Add(x[t, a] == 0)
        m.Add(end[t] == start[t] + DUR[t])

    # 真并发容量：每个 agent 在任意时刻并发任务数 <= CAP
    for a in AGENTS:
        m.AddCumulative([iv[t, a] for t in TASKS], [1] * len(TASKS), CAP[a])

    for t, pre in DEPS.items():
        for p in pre:
            m.Add(start[t] >= end[p])

    mk = m.NewIntVar(0, H, 'makespan')
    m.AddMaxEquality(mk, [end[t] for t in TASKS])
    m.Minimize(mk)
    return m, x, start, end


def main():
    m, x, start, end = build()
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = 10
    s.parameters.num_search_workers = 2
    st = s.Solve(m)
    print('status:', s.StatusName(st), '| makespan:', s.ObjectiveValue(), '| wall %.3fs' % s.WallTime())
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return
    rows = []
    for t in TASKS:
        who = next(a for a in AGENTS if s.Value(x[t, a]))
        rows.append((t, SKILL[t], DUR[t], who, s.Value(start[t]), s.Value(end[t])))
    for r in sorted(rows, key=lambda r: (r[3], r[4])):
        print('  task %d skill=%-3s dur=%2d agent=%s [%3d,%3d)' % r)
    # 校验并发确实没超
    for a in AGENTS:
        ivs = [(s.Value(start[t]), s.Value(end[t])) for t in TASKS
               if s.Value(x[t, a])]
        ev = []
        for stt, en in ivs:
            ev += [(stt, 1), (en, -1)]
        ev.sort()
        cur = peak = 0
        for _, d in ev:
            cur += d
            peak = max(peak, cur)
        print('  agent %s capacity=%d peak_concurrency=%d %s' % (a, CAP[a], peak, 'OK' if peak <= CAP[a] else 'VIOLATION'))


if __name__ == '__main__':
    main()

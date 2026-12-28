#!/usr/bin/env python3
"""How-it-works diagrams for Chapter 2: plain, gstack, pstack and HippoStack, as they ran in the benchmark.

Usage: python3 -I diagrams.py <research_dir>
Writes charts/c2_how_<name>.svg and .png (same fonts and inks as charts.py).

Every box says who does the step and on which model, as observed (configurations dossier sections 2-3; pstack-cc counts
from the VM run.json files). One encoding repeats across all four figures:
  - blue box: the step that writes the code (the question each design answers differently);
  - grey dashed box: part of the design that did not run in this benchmark, with the reason on the box.
Counts on the boxes are from the Opus runs unless marked.
"""
import os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

INK, INK2, GRID, GHOST = '#191919', '#666666', '#d0d0d0', '#9a9a9a'
CODE, CODE_FILL = '#257de0', '#eaf3fd'
plt.rcParams['svg.hashsalt'] = 'hippostack'  # deterministic SVG ids (Dec 28)
plt.rcParams.update({'font.family': ['Helvetica Neue', 'Helvetica', 'Arial', 'DejaVu Sans'], 'font.size': 13,
                     'text.color': INK, 'svg.fonttype': 'none'})


class Canvas:
    """Layout in a W x H grid of units (1 unit = 0.1 inch)."""
    def __init__(self, w, h, title, sub):
        self.fig = plt.figure(figsize=(w / 10, h / 10))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w); self.ax.set_ylim(0, h); self.ax.axis('off')
        self.ax.text(2, h - 2.5, title, fontsize=17, fontweight='bold', va='top')
        self.ax.text(2, h - 6.2, sub, fontsize=12.5, color=INK2, va='top')

    def box(self, x, y, w, h, head, body='', kind='step'):
        """x, y = lower-left corner. kind: step | code | ghost | io."""
        ec, fc, ls, tc = {'step': (INK, 'white', '-', INK), 'code': (CODE, CODE_FILL, '-', INK),
                          'ghost': (GHOST, 'white', (0, (4, 3)), GHOST), 'io': (GRID, '#f5f5f5', '-', INK)}[kind]
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=1.2', linewidth=2 if kind == 'code' else 1.3,
                                         edgecolor=ec, facecolor=fc, linestyle=ls))
        cx = x + w / 2
        if body:
            self.ax.text(cx, y + h - 2.0, head, ha='center', va='top', fontsize=13, fontweight='bold', color=tc)
            self.ax.text(cx, y + h - 4.6, body, ha='center', va='top', fontsize=11.5, color=tc if kind == 'ghost' else INK2,
                         linespacing=1.35)
        else:
            self.ax.text(cx, y + h / 2, head, ha='center', va='center', fontsize=13, fontweight='bold', color=tc)
        return dict(l=(x, y + h / 2), r=(x + w, y + h / 2), t=(cx, y + h), b=(cx, y), c=(cx, y + h / 2))

    def arrow(self, p, q, label='', ghost=False, both=False, lpos=0.5, loff=(0, 1.2), ha='center', rad=0.0):
        col = GHOST if ghost else INK2
        self.ax.annotate('', xy=q, xytext=p, arrowprops=dict(arrowstyle='<|-|>' if both else '-|>', color=col, lw=1.3,
                         linestyle=(0, (4, 3)) if ghost else '-', shrinkA=2, shrinkB=2, mutation_scale=14,
                         connectionstyle=f'arc3,rad={rad}'))
        if label:
            mx, my = p[0] + (q[0] - p[0]) * lpos + loff[0], p[1] + (q[1] - p[1]) * lpos + loff[1]
            self.ax.text(mx, my, label, ha=ha, va='bottom', fontsize=11, color=GHOST if ghost else INK2, style='italic')

    def note(self, x, y, text, color=INK2, size=11.5, ha='left'):
        self.ax.text(x, y, text, fontsize=size, color=color, va='top', ha=ha, linespacing=1.4)

    def legend(self, y, ghost=True):
        self.ax.add_patch(FancyBboxPatch((2, y - 1.6), 3.2, 1.8, boxstyle='round,pad=0,rounding_size=0.5', lw=2, ec=CODE, fc=CODE_FILL))
        self.ax.text(6, y - 0.7, 'writes the code', fontsize=11.5, color=INK2, va='center')
        if not ghost: return
        self.ax.add_patch(FancyBboxPatch((22, y - 1.6), 3.2, 1.8, boxstyle='round,pad=0,rounding_size=0.5', lw=1.3, ec=GHOST, fc='white',
                                         linestyle=(0, (4, 3))))
        self.ax.text(26, y - 0.7, 'designed, but did not run in this benchmark', fontsize=11.5, color=INK2, va='center')

    def save(self, out, name):
        os.makedirs(f'{out}/charts', exist_ok=True)
        self.fig.savefig(f'{out}/charts/{name}.svg', metadata={'Date': None})
        self.fig.savefig(f'{out}/charts/{name}.png', dpi=200, facecolor='white')
        plt.close(self.fig)


def plain(out):
    c = Canvas(130, 34, 'Plain Claude Code: one session does everything',
                'One Opus 5.6 session at high effort, no skills, no hooks, no helpers (0 subagents in every run).')
    t = c.box(4, 10, 22, 9, 'The task', kind='io')
    l = c.box(40, 7, 50, 15, 'One session · Opus 5.6', 'reads the code, writes the change,\nruns the tests, decides it is done', kind='code')
    p = c.box(104, 10, 22, 9, 'Patch', kind='io')
    c.arrow(t['r'], l['l']); c.arrow(l['r'], p['l'])
    c.legend(4, ghost=False)
    c.save(out, 'c2_how_plain')


def gstack(out):
    c = Canvas(160, 74, 'gstack: four scripted steps, all run by the same Opus session',
                'The runner sent /autoplan, "Build it.", /review and /qa as four turns. Only the plan reviews used helpers; the lead wrote all the code.')
    y = 34; h = 14
    t = c.box(2, y + 2, 15, 10, 'The task', kind='io')
    s1 = c.box(22, y, 27, h, '1  /autoplan', 'Lead · Opus 5.6\nwrites the plan')
    s2 = c.box(60, y, 27, h, '2  "Build it."', 'Lead · Opus 5.6\nwrites all the code', kind='code')
    s3 = c.box(92, y, 27, h, '3  /review', 'Lead · Opus 5.6\nreviews and fixes')
    s4 = c.box(124, y, 27, h, '4  /qa', 'Lead · Opus 5.6\ntests and fixes')
    p = c.box(124, 10, 27, 9, 'Patch', kind='io')
    c.arrow(t['r'], s1['l']); c.arrow(s1['r'], s2['l'], 'approval gate:\nfixed reply', loff=(0, 1.0))
    c.arrow(s2['r'], s3['l']); c.arrow(s3['r'], s4['l']); c.arrow(s4['b'], p['t'])
    rv = c.box(20, 8, 31, 15, 'Plan reviewers × 4-6', 'CEO, engineering, DX, spec\nOpus 5.6 subagents, read-only')
    c.arrow(rv['t'], s1['b'], 'review the plan', both=True, loff=(1.2, -1.2), ha='left')
    cx = c.box(56, 8, 31, 15, 'Codex "outside voice"', 'second-vendor reviewer\nnot installed (Claude only)', kind='ghost')
    c.arrow(cx['l'], rv['r'], ghost=True)
    oh = c.box(22, 54, 27, 10, '/office-hours', 'not part of the runner', kind='ghost')
    sh = c.box(124, 54, 27, 10, '/gstack-ship', 'no shipping step', kind='ghost')
    c.arrow((35.5, 54), (35.5, s1['t'][1] + 0.3), ghost=True)
    c.arrow(s4['t'], sh['b'], ghost=True)
    c.note(92, 22, 'On RoadmapBench the 2-hour\nlimit stopped gstack before\n/review in 6 of 18 classified\nruns, and before /qa in 7.')
    c.legend(4)
    c.save(out, 'c2_how_gstack')


def pstack(out):
    c = Canvas(160, 64, 'pstack: the lead designs and checks; fresh developers write the code',
                'Opus 5.6 everywhere. pstack-cc (its Claude Code build) shown; the Cursor-tree runs work the same way.')
    y = 26
    t = c.box(2, y + 2, 17, 10, 'The task', kind='io')
    lead = c.box(26, y - 2, 34, 18, 'Lead · Opus 5.6', 'traces the code, designs the change,\nplans it, owns the todo list')
    dev = c.box(76, y - 2, 34, 18, 'Developer(s) · Opus 5.6', '"poteto-agent", fresh context\n1 per SWE job, up to 4 on RoadmapBench', kind='code')
    ver = c.box(124, y, 32, 14, 'Lead verifies', '"Prove It Works"\nre-runs the tests')
    p = c.box(124, 6, 32, 9, 'Patch', kind='io')
    c.arrow(t['r'], lead['l']); c.arrow(lead['r'], dev['l'], 'hands off the code', loff=(0, 1.0))
    c.arrow(dev['r'], ver['l'], 'hands back', loff=(0, 1.0)); c.arrow(ver['b'], p['t'])
    c.note(26, y - 4.5, 'No developer at all in 11 of 47 SWE jobs and 2 of 19 RoadmapBench jobs:\nthe lead wrote the code itself.')
    pn = c.box(70, 43.6, 46, 10.4, 'Review panels', 'one seat each: Fable, Opus, Gemini\nClaude-only here; not seen in the runs', kind='ghost')
    c.arrow(pn['b'], dev['t'], ghost=True)
    c.legend(4)
    c.save(out, 'c2_how_pstack')


def hippostack(out):
    c = Canvas(170, 100, 'HippoStack: a Haiku manager, three ways to staff the job',
                'The router sends almost every job to the "solo" lane. The three versions tested differ only in who writes the code.')
    t = c.box(4, 76, 18, 9, 'The task', kind='io')
    r = c.box(32, 74, 40, 13, 'Router · Haiku 5.5 session', 'solo lane for anything up to\nabout 30 files')
    ch = c.box(96, 74, 70, 13, 'Chain lane: Fable CTO → Opus manager → Sonnet developers',
               'for big jobs that split into parallel parts · never ran in 66 tasks', kind='ghost')
    c.arrow(t['r'], r['l']); c.arrow(r['r'], ch['l'], 'big jobs only', ghost=True, loff=(0, 1.0))
    cols = [(4, 'v4g'), (60, 'v4j'), (116, 'v4k')]
    for x, v in cols:
        c.ax.text(x + 25, 66, v, ha='center', fontsize=15, fontweight='bold')
    # v4g: the Haiku lead codes; Fable reads the diff once.
    a = c.box(4, 46, 50, 15, 'Lead · Haiku 5.5', 'writes the code itself\nand writes the report', kind='code')
    b = c.box(4, 24, 50, 14, 'Reviewer · Fable 5.2', 'reads the diff once, at the end\n(38 of 47 SWE runs)')
    c.arrow(a['b'], b['t'], 'diff', loff=(1.2, -1.2), ha='left')
    # v4j: the Haiku lead hands the code to a Sonnet developer.
    a2 = c.box(60, 52, 50, 9, 'Lead · Haiku 5.5', 'briefs, checks, reports')
    d2 = c.box(60, 36, 50, 12, 'Developer · Sonnet 5.6', 'writes the code (the lead did it\nhimself in 16 of 47 SWE runs)', kind='code')
    b2 = c.box(60, 24, 50, 9, 'Reviewer · Fable 5.2', '20 of 47 SWE runs')
    c.arrow(a2['b'], d2['t']); c.arrow(d2['b'], b2['t'])
    # v4k: the lead forwards the exact words to one Opus developer and is locked out of the code.
    a3 = c.box(116, 52, 50, 9, 'Lead · Haiku 5.5', 'forwards the exact words, checks')
    d3 = c.box(116, 36, 50, 12, 'Developer · Opus 5.6', 'plans and writes the code\n(45 of 47 SWE, 19 of 19 RoadmapBench)', kind='code')
    k3 = c.box(116, 24, 50, 9, 'Hands-off hook', 'keeps the lead out of the code while a job is open')
    c.arrow(a3['b'], d3['t'])
    for x, _ in cols:
        c.arrow((r['b'][0], r['b'][1]), (x + 25, 67.8), rad=0.0)
    c.box(4, 9, 162, 10, 'Every version: job hooks', 'open a job folder at the start; at the end, refuse to finish until proof files and a report exist '
          '(the 10-second hooks often timed out under load, and then nothing was checked)')
    c.legend(4)
    c.save(out, 'c2_how_hippostack')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for f in (plain, gstack, pstack, hippostack):
        f(out)
    print('wrote charts/c2_how_{plain,gstack,pstack,hippostack}.{svg,png}')

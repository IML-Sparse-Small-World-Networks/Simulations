"""Run python plot_geodesics.py [folder] beside path_summary-LAMBDA-ELL.csv.
For a size sweep put each size's files in n=2000000/ etc. under folder.
Assumes the simulator's two ell rules. Keep the source radius fixed across sizes.
"""
import argparse
import csv
import math
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

COLORS = ['#006c74', '#bc501f', '#5242a0', '#866500']


def read_trials(path):
    gaps = []
    total = 0
    with path.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            total += 1
            shared = int(row['common_subsequence_vertices']) - 1
            avg = float(row['average_distance_hops'])
            if shared < 0 or not math.isfinite(avg) or avg < shared:
                raise ValueError(f'{path}, trial {total}: inconsistent hop counts')
            if shared:
                gaps.append(100 * (avg - shared) / shared)
    if not total:
        raise ValueError(f'{path} contains no trials')
    return np.sort(gaps), total


def draw(folder):
    groups = {}
    for path in sorted(folder.rglob('path_summary-*-*.csv')):
        lam, ell = map(float, path.stem.split('-')[1:])
        match = re.fullmatch(r'n=(\d+)', path.parent.name)
        n = int(match[1]) if match else None
        if n is None:
            rule = f'ℓ = {ell:,.6g}'
        elif math.isclose(ell, n/5):
            rule = 'ℓ = n/5'
        elif math.isclose(ell, math.sqrt(n)):
            rule = 'ℓ = √n'
        else:
            raise ValueError(f'Unknown shortcut range for {path}')
        key = rule, lam, n
        if key in groups:
            raise ValueError(f'Duplicate settings in {path}')
        groups[key] = read_trials(path)
    if not groups:
        raise SystemExit('No path_summary-LAMBDA-ELL.csv files found')
    sizes = {key[2] for key in groups}
    if None in sizes and len(sizes) > 1:
        raise SystemExit('Put all input files in n=SIZE folders for a size sweep.')
    sweep = len(sizes) > 1
    rules = sorted({key[0] for key in groups})
    lambdas = sorted({key[1] for key in groups})
    fig, axes = plt.subplots(2, len(rules), squeeze=False, sharey='row',
                             figsize=(max(7, 5*len(rules)), 6.7),
                             height_ratios=[3, 1], layout='constrained')
    fig.suptitle('How close is the geodesic ratio to 1?', fontsize=17, weight='bold')
    for col, rule in enumerate(rules):
        top, bottom = axes[:, col]
        top.set_title(rule, pad=12)
        for i, lam in enumerate(lambdas):
            color = COLORS[i % len(COLORS)]
            rows = sorted((n, g, t) for (r, l, n), (g, t) in groups.items()
                          if r == rule and l == lam)
            if not rows:
                continue
            label = f'λ = {lam:g}'
            zero = [100*(t-len(g))/t for n,g,t in rows]
            if sweep:
                x = [n for n,g,t in rows]
                means = [g.mean() if len(g) else np.nan for n,g,t in rows]
                top.plot(x, means, 'o-', color=color, label=label)
                bottom.plot(x, zero, 'o-', color=color)
            else:
                _, g, t = rows[0]
                if len(g):
                    top.step(np.r_[0,g], 100*np.arange(len(g)+1)/len(g),
                             where='post', color=color, lw=2, label=label)
                bottom.scatter(zero, [label], color=color, s=48)
        for ax in (top, bottom):
            ax.spines[['top','right']].set_visible(False)
            ax.grid(alpha=.18)
            ax.set_axisbelow(True)
            if sweep:
                ax.set_xscale('log')
                ax.yaxis.set_major_formatter(PercentFormatter(100))
                ax.set_ylim(bottom=0)
        if sweep:
            top.set_yscale('symlog', linthresh=1)
            top.yaxis.set_major_formatter(PercentFormatter(100, decimals=2))
            top.axhline(0, color='black', ls='--')
            bottom.set_xlabel('Graph size n (log scale)')
            bottom.set_ylim(-3,103)
        else:
            top.set_xscale('symlog', linthresh=1)
            top.set_xlim(left=0, right=max(1, top.get_xlim()[1]))
            top.set_xticks([0, .5] + [10**i for i in range(10) if 10**i <= top.get_xlim()[1]])
            top.xaxis.set_major_formatter('{x:g}')
            top.set_ylim(0,104)
            top.yaxis.set_major_formatter(PercentFormatter(100))
            top.set_xlabel('Excess above 1 (%)  ·  log scale beyond 1%')
            bottom.set_xlim(-3,103)
            bottom.xaxis.set_major_formatter(PercentFormatter(100))
            bottom.set_xlabel('Trials with no shared edges')
        if top.lines:
            top.legend(frameon=False, loc='best')
    axes[0,0].set_ylabel('Mean excess (%) · log above 1%' if sweep else 'Valid trials at or below threshold')
    if sweep:
        axes[1,0].set_ylabel('No shared edges')
    fig.supxlabel('Excess = 100 × (mean hops / shared hops − 1). Only trials with shared edges enter the ratio.', fontsize=10)
    fig.savefig(folder/'geodesics.png', dpi=200)
    plt.close(fig)
    with (folder/'geodesics.csv').open('w', newline='') as f:
        out = csv.writer(f)
        out.writerow(['ell_rule','lambda','n','trials','zero_shared','mean_ratio','median_ratio','fraction_valid_within_5pct'])
        for (rule,lam,n),(g,t) in sorted(groups.items()):
            stats = [1+g.mean()/100,1+np.median(g)/100,np.mean(g<=5+1e-10)] if len(g) else ['']*3
            out.writerow([rule,lam,n,t,t-len(g),*stats])
            print(rule, 'lambda', lam, 'n', n, 'zero shared', t-len(g), '/', t, 'mean ratio', stats[0] or 'undefined')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', default=Path(__file__).resolve().parent)
    draw(parser.parse_args().folder)

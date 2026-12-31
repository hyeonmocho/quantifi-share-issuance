"""성과 폴더의 롱·숏 분해 원장으로 레그별 NAV와 수익 기여 그래프를 그린다."""
from pathlib import Path
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import dates as md, font_manager

ROOT = Path(__file__).resolve().parent
LONG, SHORT, BOTH, INDEX = '#197867', '#52658d', '#922d3e', '#2b2f36'
OOS = pd.Timestamp('2020-12-31')
BASE = pd.Timestamp('2026-09-01')


def read(name):
    return pd.read_csv(ROOT/'성과'/name, index_col='date', parse_dates=True)


def main():
    monthly, daily = read('롱숏분해_월별.csv'), read('롱숏분해_일별.csv')
    index = pd.read_csv(ROOT/'보고서/일별_NAV.csv', index_col='날짜', parse_dates=True)['KOSPI200 지수_NAV']
    for family in ('Malgun Gothic', 'Noto Sans CJK KR', 'AppleGothic'):
        if any(f.name == family for f in font_manager.fontManager.ttflist):
            plt.rcParams['font.family'] = family
            break
    plt.rcParams.update({'axes.unicode_minus': False, 'svg.fonttype': 'path', 'svg.hashsalt': 'quantifi'})
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.2))
    fig.subplots_adjust(left=.06, right=.88, top=.76, bottom=.16, wspace=.36)
    fig.text(.06, .93, '발행주식 수 전략   |   롱·숏 분리 성과', fontsize=18, fontweight='bold', color='#202738')
    fig.text(.06, .875, '각 레그에 원금 1을 따로 둔 NAV · 거래비용(왕복 50bp)과 숏 대차료(연 3%) 반영', fontsize=10, color='#49566b')

    oos = monthly.loc[monthly.index > OOS]
    live = daily.loc[daily.index >= BASE]
    since = live.copy()
    since.iloc[0] = 0   # 9월 1일 종가 = 1
    names = (('롱단독', '롱', LONG), ('숏단독', '숏', SHORT), ('전략', '롱숏 합산', BOTH))
    first = pd.DataFrame(1.0, index=[OOS], columns=oos.columns)
    left = pd.concat([first, (1+oos).cumprod()])
    right = (1+since).cumprod()
    for ax, data, title in ((axes[0], left, f'OOS 2021.01 ~ {left.index[-1]:%Y.%m} (월말, 로그축)'),
                            (axes[1], right, f'OOS 이후 2026.09.01 ~ {right.index[-1]:%Y.%m.%d} (일별)')):
        ends = [(data[k].iloc[-1], label, color) for k, label, color in names]
        for k, label, color in names:
            ax.plot(data.index, data[k], color=color, lw=2.2 if k != '전략' else 1.6, ls='-' if k != '전략' else '--')
        if ax is axes[1]:
            ax.plot(index.index, index, color=INDEX, lw=1.4, alpha=.7)
            ends.append((index.iloc[-1], 'KOSPI200', INDEX))
        else:
            ax.set_yscale('log')
            ticks = [t for t in (.5, 1, 2, 3, 5, 7, 10, 15) if data.min().min()*.8 < t < data.max().max()*1.2]
            ax.set_yticks(ticks, [f'{t:g}' for t in ticks])
            ax.minorticks_off()
        lo, hi = ax.get_ylim()
        f, g = (np.log, np.exp) if ax is axes[0] else (lambda x: x, lambda x: x)
        gap, prev = (f(hi)-f(lo))*.055, -np.inf
        for value, label, color in sorted(ends):
            y = max(f(value), prev+gap); prev = y
            ax.annotate(f'{label} {value-1:+.1%}', (1.01, g(y)), xycoords=('axes fraction', 'data'),
                        color=color, fontsize=9, va='center', annotation_clip=False)
        ax.axhline(1, color='#737982', lw=.8, ls=':')
        ax.set_title(title, loc='left', fontsize=11, color='#202738')
        ax.grid(axis='y', color='#e0e2e6')
        ax.spines[['top', 'right', 'left']].set_visible(False)
    axes[1].xaxis.set_major_formatter(md.DateFormatter('%m.%d'))
    fig.text(.06, .04, '롱숏 합산은 같은 원금에 롱 100%와 숏 100%를 함께 담은 전략 NAV라서 두 레그 NAV의 평균이나 곱과 같지 않다 · KOSPI200 가격지수: 네이버페이 증권',
             fontsize=8.5, color='#536070')
    target = ROOT/'보고서/롱숏분해.svg'
    tmp = target.with_suffix('.tmp')
    fig.savefig(tmp, format='svg', metadata={'Date': None})
    if 'PREVIEW' in os.environ:
        fig.savefig(os.environ['PREVIEW'], dpi=100)
    plt.close(fig)
    tmp.replace(target)
    print(right.tail(1).to_string())


if __name__ == '__main__':
    main()

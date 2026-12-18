'use client';

import { type KeyboardEvent, useState } from 'react';

import { BENEFIT_TABS } from '@/constants/housingBenefit';
import { cn } from '@/utils/cn';

import BenefitPanel from './benefitPanel';

const tabId = (id: string) => `benefit-tab-${id}`;

export default function BenefitTabs() {
  const [activeIndex, setActiveIndex] = useState(0);
  const active = BENEFIT_TABS[activeIndex];

  const moveTab = (event: KeyboardEvent) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!step) return;
    const next = (activeIndex + step + BENEFIT_TABS.length) % BENEFIT_TABS.length;
    setActiveIndex(next);
    document.getElementById(tabId(BENEFIT_TABS[next].id))?.focus();
  };

  return (
    <section className="mt-14 max-sm:mt-8">
      <div role="tablist" aria-label="주거급여 안내" onKeyDown={moveTab} className="flex">
        {BENEFIT_TABS.map((tab, index) => (
          <button
            key={tab.id}
            id={tabId(tab.id)}
            type="button"
            role="tab"
            aria-selected={index === activeIndex}
            aria-controls="benefit-panel"
            tabIndex={index === activeIndex ? 0 : -1}
            onClick={() => setActiveIndex(index)}
            className={cn(
              'h-15 flex-1 border text-title not-first:-ml-px font-bold max-sm:h-12 max-sm:text-caption',
              index === activeIndex
                ? 'border-portal-600 border-b-white bg-white text-portal-600'
                : 'border-portal-200 border-b-portal-600 bg-portal-50 hover:bg-portal-100',
            )}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <BenefitPanel tab={active} labelId={tabId(active.id)} />
    </section>
  );
}

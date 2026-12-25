import type { LocationQuery, LocationQueryRaw } from 'vue-router';

export type AutomationTab = 'workflows' | 'machines';

export function automationTabFor(query: LocationQuery): AutomationTab {
  if (typeof query.workflow === 'string' && query.workflow) return 'workflows';
  if (typeof query.machine === 'string' && query.machine) return 'machines';
  return query.tab === 'machines' ? 'machines' : 'workflows';
}

export function automationQuery(
  query: LocationQuery,
  tab: AutomationTab,
  id?: string,
): LocationQueryRaw {
  const next = { ...query };
  next.tab = tab;
  delete next.workflow;
  delete next.machine;
  if (id) next[tab === 'workflows' ? 'workflow' : 'machine'] = id;
  return next;
}

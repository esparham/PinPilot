import type { PublishedForm } from '~/utils/forms';

export function useWorkflowForms() {
  const forms = useState<PublishedForm[]>('workflow-forms', () => []);

  async function refresh() {
    forms.value = await $fetch<PublishedForm[]>('/api/forms');
  }

  function update(form: PublishedForm) {
    forms.value = [form, ...forms.value.filter((previous) => previous.id !== form.id)];
  }

  return { forms, refresh, update };
}

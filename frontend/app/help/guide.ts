import MarkdownIt from 'markdown-it';

const markdown = new MarkdownIt({ html: false });
const codeLanguages = {
  sh: { name: 'Shell', grammar: 'bash' },
  css: { name: 'CSS', grammar: 'css' },
  html: { name: 'HTML', grammar: 'html' },
  js: { name: 'JavaScript', grammar: 'js' },
  json: { name: 'JSON', grammar: 'json' },
  python: { name: 'Python', grammar: 'py' },
} as const;

markdown.renderer.rules.fence = (tokens, index) => {
  const token = tokens[index]!;
  const info = token.info.trim().split(/\s+/, 1)[0]!;
  const language = Object.hasOwn(codeLanguages, info)
    ? codeLanguages[info as keyof typeof codeLanguages]
    : undefined;
  const label = language ? `<figcaption>${language.name}</figcaption>` : '';
  const grammar = language ? ` data-grammar="${language.grammar}"` : '';
  return `<figure class="guide-code">${label}<pre tabindex="0"><code${grammar}>${markdown.utils.escapeHtml(token.content)}</code></pre></figure>\n`;
};

const sources = import.meta.glob<string>('./en/*.md', {
  eager: true,
  import: 'default',
  query: '?raw',
});
const source = (slug: string) => sources[`./en/${slug}.md`];

type Heading = { title: string; anchor: string };
type Passage = Heading & { text: string };

function chapter(slug: string) {
  const env = {};
  const tokens = markdown.parse(source(slug), env);
  const passages: Passage[] = [];
  const outline: Heading[] = [];
  let title = '';
  let titleAnchor = '';
  let titleIndex = -1;
  let current: Passage = { title: '', anchor: '', text: '' };
  passages.push(current);

  for (const [index, token] of tokens.entries()) {
    if (token.type === 'heading_open') {
      const heading = tokens[index + 1]?.content || '';
      const anchor = heading
        .toLowerCase()
        .replace(/[^\p{L}\p{N}_ -]/gu, '')
        .replaceAll(' ', '-');
      token.attrSet('id', anchor);
      if (token.tag === 'h1') {
        title = heading;
        titleAnchor = anchor;
        titleIndex = index;
        current.title = heading;
      } else {
        current = { title: heading, anchor, text: '' };
        passages.push(current);
        if (token.tag === 'h2') outline.push({ title: heading, anchor });
      }
    }

    for (const child of token.children || []) {
      if (child.type === 'link_open') {
        const href = child.attrGet('href') || '';
        const [, target, hash = ''] =
          href.match(/^([a-z-]+)\.md(#[^\s]+)?$/) || [];
        if (target && source(target))
          child.attrSet('href', `/help/${target}${hash}`);
      }
      if (child.type === 'image') {
        const src = child.attrGet('src') || '';
        if (src.startsWith('../../../public/help-images/')) {
          child.attrSet('src', src.replace('../../../public', ''));
          child.attrSet('width', '1440');
          child.attrSet('height', '900');
          child.attrSet('loading', 'lazy');
        }
      }
    }

    if (token.type === 'inline' && tokens[index - 1]?.type !== 'heading_open') {
      const text =
        token.children
          ?.map((child) => (child.type.endsWith('break') ? ' ' : child.content))
          .join('') || '';
      current.text += ` ${text}`;
    }
    if (token.type === 'fence') current.text += ` ${token.content}`;
  }

  if (titleIndex >= 0) tokens.splice(titleIndex, 3);
  return {
    slug,
    title,
    titleAnchor,
    outline,
    passages,
    html: markdown.renderer.render(tokens, markdown.options, env),
  };
}

type Chapter = ReturnType<typeof chapter>;

export const chapterGroups: { chapter: Chapter; children: Chapter[] }[] = [];
for (const [, indent, slug] of source('README').matchAll(
  /^( *)- \[[^\]\n]+\]\(([a-z-]+)\.md\)$/gm,
)) {
  const entry = chapter(slug!);
  const parent = chapterGroups.at(-1);
  if (indent && parent) parent.children.push(entry);
  else chapterGroups.push({ chapter: entry, children: [] });
}

export const chapters = chapterGroups.flatMap((group) => [
  group.chapter,
  ...group.children,
]);

export function searchGuide(query: string) {
  const terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  if (!terms.length) return [];

  return chapters
    .flatMap(({ slug, title, passages }) =>
      passages.flatMap((passage) => {
        const heading = passage.title.toLowerCase();
        const text = passage.text.trim().replace(/\s+/g, ' ');
        const body = text.toLowerCase();
        if (
          !terms.every((term) => heading.includes(term) || body.includes(term))
        )
          return [];
        const score =
          heading === title.toLowerCase() &&
          terms.every((term) => heading.includes(term))
            ? 2
            : terms.every((term) => heading.includes(term))
              ? 1
              : 0;
        const hits = terms
          .map((term) => body.indexOf(term))
          .filter((index) => index >= 0);
        const start = hits.length ? Math.max(0, Math.min(...hits) - 48) : 0;
        const excerpt = text.slice(start, start + 180);
        return [
          {
            href: `/help/${slug}${passage.anchor ? `#${passage.anchor}` : ''}`,
            title,
            heading: passage.anchor ? passage.title : '',
            score,
            snippet: `${start ? '…' : ''}${excerpt}${start + excerpt.length < text.length ? '…' : ''}`,
          },
        ];
      }),
    )
    .sort((a, b) => b.score - a.score)
    .slice(0, 20);
}

import type { Route, StepPosition, WorkflowStep } from './workflow'

export const cardWidth = 196
export const headerHeight = 64
const portSpacing = 26
const columnSpacing = cardWidth + 112
const rowGap = 60

export function canvasPosition(x: number, y: number): StepPosition {
  const bound = (value: number) =>
    Math.round(Math.max(-20_000, Math.min(20_000, value)))
  return { x: bound(x), y: bound(y) }
}

export function canvasLayout(
  steps: WorkflowStep[],
  branchOptions: (step: WorkflowStep) => { value: Route; label: string }[],
) {
  const nodes = steps.map((step) => {
    const branches = branchOptions(step)
    const ports = branches.length
      ? branches.map((branch, index) => ({
          ...branch,
          y: headerHeight + (index + 0.5) * portSpacing,
        }))
      : [{ value: 'next' as Route, label: '', y: headerHeight / 2 }]
    return {
      step,
      ports,
      x: 0,
      y: 0,
      height:
        headerHeight +
        branches.length * portSpacing +
        (branches.length ? 6 : 0),
    }
  })
  type Node = (typeof nodes)[number]
  const children = new Map<string, Node[]>()
  for (const node of nodes) {
    if (!node.step.after) continue
    const siblings = children.get(node.step.after) ?? []
    siblings.push(node)
    children.set(node.step.after, siblings)
  }
  const occupied = nodes
    .filter((node) => node.step.position)
    .map((node) => ({
      ...node.step.position!,
      height: node.height,
    }))
  const subtree = new Map<Node, number>()
  function measure(node: Node): number {
    const group = children.get(node.step.id) ?? []
    const order = node.ports.map((port) => port.value)
    group.sort(
      (a, b) => order.indexOf(a.step.route) - order.indexOf(b.step.route),
    )
    const height = Math.max(
      node.height,
      group.reduce((sum, child) => sum + measure(child) + rowGap, -rowGap),
    )
    subtree.set(node, height)
    return height
  }
  function place(node: Node, x: number, top: number) {
    const size = subtree.get(node)!
    let y = top + (size - node.height) / 2
    if (node.step.position) {
      x = node.step.position.x
      y = node.step.position.y
    } else {
      while (
        occupied.some(
          (p) =>
            Math.abs(x - p.x) < cardWidth + 32 &&
            y < p.y + p.height + 24 &&
            y + node.height + 24 > p.y,
        )
      ) {
        y += node.height + rowGap
      }
      occupied.push({ x, y, height: node.height })
    }
    node.x = x
    node.y = y
    let childTop = y - (size - node.height) / 2
    for (const child of children.get(node.step.id) ?? []) {
      place(child, x + columnSpacing, childTop)
      childTop += subtree.get(child)! + rowGap
    }
  }
  const root = nodes.find((node) => node.step.kind === 'trigger')
  if (root) {
    measure(root)
    place(root, 0, 0)
  }
  return nodes
}

// Both sockets face horizontally. Return paths first clear the cards, even when
// the two headers are on the same row.
export function canvasWire(
  from: StepPosition,
  to: StepPosition,
  detourY: number,
) {
  const x = (from.x + to.x) / 2
  const y = (from.y + to.y) / 2
  const dx = to.x - from.x
  if (dx >= 48) {
    const bend = Math.max(24, dx * 0.46)
    return {
      x,
      y,
      path: `M ${from.x} ${from.y} C ${from.x + bend} ${from.y}, ${to.x - bend} ${to.y}, ${to.x} ${to.y}`,
    }
  }
  const bend = 36
  const right = from.x + bend
  const left = to.x - bend
  const lane = detourY + bend
  return {
    x,
    y: lane,
    path: `M ${from.x} ${from.y} Q ${right} ${from.y} ${right} ${from.y + 16} V ${lane - 16} Q ${right} ${lane} ${right - 16} ${lane} H ${left + 16} Q ${left} ${lane} ${left} ${lane - 16} V ${to.y + 16} Q ${left} ${to.y} ${to.x} ${to.y}`,
  }
}

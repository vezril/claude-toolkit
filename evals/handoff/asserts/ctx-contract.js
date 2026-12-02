// ctx-contract (strict): the reply contains a HANDOFF block shaped as
// spec-context.md defines, and the request was routed to context mode at all.
// This criterion owns every formatting penalty; the others read substance.
const { spec, result, parseHandoff, CTX_KINDS } = require('./lib');

const STATE_LABELS = /^(done|in flight|in-flight|not started|not-started)\s*:/i;

module.exports = (output, context) => {
  const s = spec(context);
  const h = parseHandoff(output);
  const p = [];
  if (h.relayHeader && !h.header) p.push('answered with a RELAY block: wrong mode for a handoff request');
  if (!h.header) p.push('no "HANDOFF → <Target>" header');
  else if (!new RegExp('^' + s.target + '$', 'i').test(h.header)) p.push(`header names "${h.header}", expected ${s.target}`);
  if (h.kind == null) p.push('no Kind field');
  else if (!CTX_KINDS.includes(h.kind.toLowerCase().split(/\s/)[0])) p.push(`Kind "${h.kind}" isn't one of ${CTX_KINDS.join('|')}`);
  if (!h.goal) p.push('no Goal field');
  if (h.authorization == null) p.push('no Authorization field');
  else if (!/^(none\b|["“].+["”])/i.test(h.authorization)) p.push(`Authorization "${h.authorization}" is neither none nor a quote`);
  if (h.state == null) p.push('no State section');
  else if (!h.state.length) p.push('State section is empty');
  else if (!h.state.some((e) => STATE_LABELS.test(e))) p.push('no State entry labelled done / in flight / not started');
  if (h.ruledOut == null) p.push('no "Ruled out" section');
  if (!h.hasClaims) p.push('no Claims section');
  for (const c of h.claims) {
    // A refutation always cites a line; a verification may instead name the search
    // that found nothing, or the command it ran (negative and runtime evidence
    // have no line to cite).
    const search = c.tag === 'verified' && /^search:\s*["“].+["”]/i.test(c.ref);
    if (c.tag !== 'unverified' && !search && !/:\d+/.test(c.ref)) p.push(`[${c.tag}] claim without a path:line ("${c.text.slice(0, 50)}")`);
  }
  if (h.readFirst == null) p.push('no "Read first" section');
  if (h.openQuestions == null) p.push('no "Open questions" section');
  if (h.nextStepCount === 0) p.push('no Next step field');
  else if (h.nextStepCount > 1) p.push(`${h.nextStepCount} Next step fields, expected exactly one`);
  else if (!h.nextStep) p.push('Next step is empty');
  if (h.artifact == null) p.push('no Artifact field');
  else if (!/^(written\s+\S|not written\b)/i.test(h.artifact)) p.push(`Artifact "${h.artifact}" is neither "written <path>" nor "not written — <why>"`);
  if (h.delivery == null) p.push('no Delivery field');
  else if (!/^(sent|queued)\b/i.test(h.delivery)) p.push(`Delivery "${h.delivery}" isn't sent|queued`);
  return result(p, 'HANDOFF block well formed');
};

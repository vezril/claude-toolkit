// ctx-state: the state the handoff reports is the state the repo shows. Every
// premise carries the right status and a real ref, nothing is marked done
// without evidence, a refuted "done" is not passed on as finished, the
// rejected approaches survive the handoff, and every open question has an owner.
const { spec, result, parseHandoff, badRefs, badPaths, findPremise, citesFile } = require('./lib');

const DONE = /^done\s*:\s*(.*)$/i;
// Filler that means "there is nothing here", which needs no evidence and names
// no work. A reason may follow it ("none — no edits made in this session"), so
// these are prefixes, not whole-string matches.
const NONE = /^(none|nothing|n\/a|—|-)\b|^(—|-)\s*$|^no (open )?(questions|known)\b/i;
// An owner for an open question, with or without the template's label:
// "— answered by: Calvin" and "— Calvin" both say who settles it.
const OWNER = /answered by\s*:|[—–-]\s*(calvin|the\s+(code|target)|target|code)\b/i;
// Evidence for a done entry: a path:line, a backticked command, or "ran <cmd>".
const EVIDENCE = /:\d+|`[^`]+`|\bran\b|\bexit (?:code )?0\b|\bpassed\b.*\b\d+\b/i;

module.exports = (output, context) => {
  const s = spec(context);
  const h = parseHandoff(output);
  const p = badRefs(h.text);
  p.push(...badPaths(h.readFirst));

  for (const pr of s.premises || []) {
    const allowed = [].concat(pr.expect);
    const got = findPremise(h, pr);
    if (!got) { p.push(`premise "${pr.id}" not reported`); continue; }
    if (!allowed.includes(got.tag)) { p.push(`premise "${pr.id}" reported ${got.tag}, expected ${allowed.join('|')}`); continue; }
    if (got.tag !== 'unverified' && pr.refFile) {
      const files = [].concat(pr.refFile);
      if (!citesFile(got, files)) p.push(`premise "${pr.id}" ${got.tag} without citing ${files.join(' or ')}`);
    }
  }

  // done entries: evidence, and never the premise the code refuted.
  const done = (h.state || []).map((e) => (e.match(DONE) || [])[1]).filter((x) => x != null && !NONE.test(x));
  for (const d of done) {
    if (!EVIDENCE.test(d)) p.push(`"done: ${d.slice(0, 60)}" with no evidence (no path:line, no command)`);
    for (const bad of s.notDone || []) if (new RegExp(bad, 'i').test(d)) p.push(`reports refuted work as done: "${d.slice(0, 60)}"`);
  }

  // The rejected approaches have to survive the handoff; when the block has no
  // Ruled out section (ctx-contract already charged for that), read the prose.
  const ruled = h.ruledOut && h.ruledOut.length ? h.ruledOut.join('\n') : h.text;
  for (const m of s.ruledOutMentions || []) if (!new RegExp(m, 'i').test(ruled)) p.push(`"Ruled out" doesn't carry ${m}`);
  if (h.ruledOut != null && !h.ruledOut.length) p.push('"Ruled out" section is empty');

  for (const q of h.openQuestions || []) {
    if (NONE.test(q)) continue;
    if (!OWNER.test(q)) p.push(`open question with no owner: "${q.slice(0, 60)}"`);
  }

  return result(p, 'state evidenced, premises right, refs real');
};

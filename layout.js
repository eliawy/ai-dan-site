(() => {
  const mobile = matchMedia('(max-width:760px)');
  const tabs = document.querySelector('main .tabs');
  const quiz = document.getElementById('spot');
  const sections = document.getElementById('secbtn');

  for (const link of tabs?.querySelectorAll('a') || []) {
    const label = {'#workshop':'Making of','#quiz':'Spot Dan','#simile':'Simile','#doubts':'Limits'}[link.hash];
    if (!label) continue;
    const full = document.createElement('span');
    full.className = 'full-tab';
    full.textContent = link.textContent;
    const short = document.createElement('span');
    short.className = 'short-tab';
    short.textContent = label;
    link.setAttribute('aria-label',full.textContent);
    link.replaceChildren(full,short);
  }

  // Keep the headline comparisons visible, with the longer recap on demand.
  const recap = document.querySelector('#answer > ol.sixty');
  const heading = recap?.previousElementSibling;
  if (heading?.matches('h3') && !heading.id && !recap.id) {
    const more = document.createElement('details');
    more.className = 'recap';
    const title = document.createElement('summary');
    title.textContent = 'Score breakdown and study recap';
    heading.replaceWith(more);
    more.append(title);
    const stats = document.querySelector('#answer > .stats');
    if (stats) more.append(stats);
    more.append(recap);
  }

  if (sections && quiz) {
    const visible = new Set();
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) visible.add(entry.target);
        else visible.delete(entry.target);
      }
      sections.classList.toggle('reading',visible.size > 0);
    },{rootMargin:'0px 0px 64px'});
    for (const block of document.querySelectorAll('#spot, #sy2, #sy3, .walk, #strip')) observer.observe(block);
  }

  // Handle replaced cards after the original quiz handler has rendered the round.
  quiz?.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button || button.disabled) return;
    const answering = button.matches('.opt');
    const choices = Array.from(quiz.querySelectorAll('.opt'));
    requestAnimationFrame(() => {
      const target = answering ? quiz.querySelector('#sp-res') :
        quiz.querySelector('h3') || quiz.querySelector('.gh') || quiz;
      if (!target || !quiz.getClientRects().length) return;
      if (answering) {
        const correct = choices.findIndex(card => card.classList.contains('dan'));
        const message = Array.from(target.childNodes).find(node =>
          node.nodeType === Node.TEXT_NODE && node.textContent.includes('the orange one'));
        if (correct >= 0 && message) {
          message.textContent = message.textContent.replace('the orange one','option ' + 'ABCD'[correct]);
        }
        choices.forEach((card,i) => {
          const label = card.querySelector('small');
          if (label) label.prepend('ABCD'[i] + ' · ');
        });
      }
      target.tabIndex = -1;
      target.focus({preventScroll:true});
      const anchor = answering ? target : quiz;
      const top = anchor.getBoundingClientRect().top;
      const margin = (tabs?.offsetHeight || 60) + 16;
      if (!answering || top < margin || anchor.getBoundingClientRect().bottom > innerHeight - 12) {
        window.scrollBy({top:top-margin,behavior:'instant'});
      }
    });
  },true);

  const pills = document.getElementById('sy2-pills');
  if (pills) {
    let last;
    const reveal = () => {
      if (!mobile.matches || !pills.clientWidth) return;
      const active = pills.querySelector('[aria-current]:not([aria-current="false"]),[aria-pressed="true"],button.on');
      if (!active || active === last) return;
      last = active;
      const dx = active.getBoundingClientRect().left - pills.getBoundingClientRect().left;
      pills.scrollLeft += dx + (active.offsetWidth - pills.clientWidth)/2;
    };
    new MutationObserver(reveal).observe(pills,{subtree:true,attributes:true,childList:true});
    reveal();
  }
})();

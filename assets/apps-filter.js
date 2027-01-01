// The chips above the app tiles. Without scripts every app is shown and the chips stay hidden.
(() => {
  const bar = document.querySelector('.filterbar');
  const tiles = document.querySelectorAll('#apptiles li');
  if (!bar) return;
  bar.hidden = false;
  bar.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    for (const b of bar.querySelectorAll('button')) b.setAttribute('aria-pressed', String(b === button));
    for (const li of tiles) li.hidden = button.dataset.cat !== '' && li.dataset.cat !== button.dataset.cat;
  });
})();

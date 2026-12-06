(() => {
  const video = document.querySelector('#aquon-video');
  const button = document.querySelector('#play-aquon');
  if (!video || !button) return;
  video.muted = true;
  button.hidden = false;
  const update = () => { button.textContent = video.paused ? 'Play video' : 'Pause video'; };
  const play = () => {
    const result = video.play();
    if (result && typeof result.catch === 'function') result.catch(update);
  };
  button.addEventListener('click', () => { if (video.paused) play(); else video.pause(); });
  ['play', 'pause', 'ended', 'error'].forEach(event => video.addEventListener(event, update));
  const wantsPlay = new URLSearchParams(location.search).get('play') === '1';
  const reduceMotion = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (wantsPlay && !reduceMotion) play();
})();

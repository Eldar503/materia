;(() => {
  const section = document.querySelector('#about.company');
  if (!section) return;
  const controls = section.querySelectorAll('[data-city]');
  const details = section.querySelectorAll('[data-place]');
  const pins = section.querySelectorAll('[data-cities]');
  controls.forEach(button => button.addEventListener('click', () => {
    const city = button.dataset.city;
    controls.forEach(control => control.setAttribute('aria-pressed', String(control.dataset.city === city)));
    details.forEach(detail => { detail.hidden = detail.dataset.place !== city; });
    pins.forEach(pin => pin.classList.toggle('is-selected', pin.dataset.cities.split(' ').includes(city)));
  }));
})();

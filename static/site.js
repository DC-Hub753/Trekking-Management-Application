const menu = document.querySelector('.menu');
menu.addEventListener('click', () => {
  const open = document.querySelector('nav').classList.toggle('open');
  menu.setAttribute('aria-expanded', String(open));
});

const dialog = document.querySelector('dialog');
const field = dialog.querySelector('input');
let pending;
document.addEventListener('submit', event => {
  const form = event.target;
  if (!form.dataset.confirm || pending === form) return;
  event.preventDefault();
  pending = form;
  dialog.querySelector('h2').textContent = form.hasAttribute('data-assignment')
    ? 'Assign ' + form.elements.staff_id.selectedOptions[0].textContent.trim() +
      ' to ' + form.dataset.assignment + '?' : form.dataset.confirm;
  field.value = '';
  field.required = form.hasAttribute('data-delete');
  field.parentElement.hidden = !field.required;
  const reason = dialog.querySelector('.dialog-reason');
  reason.hidden = !form.hasAttribute('data-reason');
  reason.querySelector('textarea').value = '';
  reason.querySelector('textarea').required = !reason.hidden;
  dialog.returnValue = '';
  dialog.showModal();
});
dialog.querySelector('[type=button]').onclick = () => dialog.close();
dialog.onclose = () => {
  if (dialog.returnValue === 'yes') {
    if (field.required) pending.elements.confirmation.value = field.value;
    if (pending.hasAttribute('data-reason')) {
      pending.elements.reason.value = dialog.querySelector('.dialog-reason textarea').value.trim();
      if (!pending.elements.reason.value) { pending = null; return; }
    }
    pending.requestSubmit();
  }
  pending = null;
};

const navigation = document.querySelector('nav');
function closeMenu() {
  navigation.classList.remove('open');
  menu.setAttribute('aria-expanded', 'false');
}
navigation.addEventListener('click', event => {
  if (event.target.closest('a')) closeMenu();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && navigation.classList.contains('open')) {
    closeMenu();
    menu.focus();
  }
});
for (const input of document.querySelectorAll('[data-common]')) {
  const blocked = JSON.parse(input.dataset.common);
  input.addEventListener('input', () => {
    const value = input.value;
    const weak = [...value.trim()].length < 8 || new Set(value).size < 4 ||
      blocked.includes(value.toLowerCase());
    input.setCustomValidity(weak ? 'Use a less predictable password of at least 8 characters.' : '');
  });
}

const reservation = document.querySelector('#reservation');
if (reservation) {
  const count = reservation.elements.count;
  const guests = document.querySelector('#guests');
  const template = document.querySelector('#guest');
  const currency = new Intl.NumberFormat('en-IN', {
    style: 'currency', currency: 'INR', maximumFractionDigits: 0
  });
  function updateGroup() {
    if (!count.validity.valid) return;
    const size = count.valueAsNumber;
    while (guests.childElementCount >= size) guests.lastElementChild.remove();
    while (guests.childElementCount < size - 1) {
      const row = template.content.cloneNode(true);
      row.querySelector('span').textContent = (guests.childElementCount + 2) + '.';
      guests.append(row);
    }
    const price = reservation.dataset.price;
    const total = price === '' ? 'Price on request' : currency.format(Number(price) * size);
    reservation.querySelector('output').value = total;
    const due = reservation.elements.preference.value === 'Advance' ? Math.ceil(Number(price)*size/5) : Number(price)*size;
    reservation.querySelector('#due').textContent = price === '' ? 'Amount to be agreed with organizer.' :
      'Initial amount due · ' + currency.format(due) + ' · Remaining after initial payment · ' + currency.format(Number(price)*size-due);

    reservation.dataset.confirm = 'Reserve ' + size + (size === 1 ? ' place' : ' places') +
      ' for ' + document.querySelector('h1').textContent + '? Total · ' + total;
  }
  reservation.elements.preference.addEventListener('change', updateGroup);
  count.addEventListener('input', updateGroup);
  updateGroup();
}

for (const toast of document.querySelectorAll('.toast-message')) {
 const dismiss=()=>{toast.classList.add('fading');setTimeout(()=>toast.remove(),250)};
 toast.querySelector('button').onclick=dismiss;
 setTimeout(dismiss,['danger','warning'].includes(toast.dataset.category)?5000:3000);
}
for(const a of document.querySelectorAll('nav a')){
 if(a.pathname===location.pathname){a.classList.add('active');a.setAttribute('aria-current','page');}
}

const reasonInput = dialog.querySelector('.dialog-reason textarea');
reasonInput.addEventListener('input', () => reasonInput.setCustomValidity(
 reasonInput.required && !reasonInput.value.trim() ? 'Enter a reason.' : ''));
dialog.addEventListener('close', () => reasonInput.setCustomValidity(''));

// ── Navigation ────────────────────────────────────────────────
document.getElementById('navToggle')?.addEventListener('click', function () {
  const links = document.querySelector('.nav-links');
  if (links) {
    links.style.display = links.style.display === 'flex' ? 'none' : 'flex';
    links.style.flexDirection = 'column';
    links.style.position = 'absolute';
    links.style.top = '68px';
    links.style.left = '0';
    links.style.right = '0';
    links.style.background = 'rgba(15,17,23,.97)';
    links.style.padding = '16px 24px';
    links.style.gap = '6px';
    links.style.borderBottom = '1px solid rgba(255,255,255,.07)';
  }
});

// Navbar scroll effect
window.addEventListener('scroll', function () {
  const navbar = document.getElementById('navbar');
  if (navbar) {
    if (window.scrollY > 40) {
      navbar.style.background = 'rgba(15,17,23,0.98)';
      navbar.style.boxShadow = '0 4px 30px rgba(0,0,0,0.5)';
    } else {
      navbar.style.background = 'rgba(15,17,23,0.92)';
      navbar.style.boxShadow = 'none';
    }
  }
});

// Auto-dismiss alerts
document.querySelectorAll('.alert').forEach(alert => {
  setTimeout(() => {
    alert.style.transition = 'opacity 0.5s';
    alert.style.opacity = '0';
    setTimeout(() => alert.remove(), 500);
  }, 4500);
});

// ── AOS Init ──────────────────────────────────────────────────
if (typeof AOS !== 'undefined') {
  AOS.init({ duration: 650, once: true, offset: 60 });
}

// ── Password toggle ───────────────────────────────────────────
function togglePass(inputId, btn) {
  const input = document.getElementById(inputId);
  const icon  = btn.querySelector('i');
  if (!input) return;
  if (input.type === 'password') {
    input.type = 'text';
    icon.className = 'fas fa-eye-slash';
  } else {
    input.type = 'password';
    icon.className = 'fas fa-eye';
  }
}

// ── Score bar animation ───────────────────────────────────────
function animateScoreBars() {
  document.querySelectorAll('.score-fill-full').forEach(bar => {
    const w = bar.style.width;
    bar.style.width = '0';
    setTimeout(() => { bar.style.width = w; }, 300);
  });
}
document.addEventListener('DOMContentLoaded', animateScoreBars);

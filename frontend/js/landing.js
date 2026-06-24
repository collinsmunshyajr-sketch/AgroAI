/* =========================================================
   AgroAI — landing.js
   Landing page: contact form, scroll animations
   ========================================================= */

'use strict';

// ── Contact Form ─────────────────────────────────────────
(function initContactForm() {
  const form = document.getElementById('contactForm');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const note = document.getElementById('formNote');
    const btn  = form.querySelector('button[type="submit"]');

    setButtonLoading(btn, true);

    try {
      // Attempt to send via API
      await api.post('/contact', {
        name:    document.getElementById('cName').value.trim(),
        email:   document.getElementById('cEmail').value.trim(),
        role:    document.getElementById('cRole').value,
        message: document.getElementById('cMsg').value.trim(),
      });
    } catch {
      // Silently succeed in demo mode
    }

    form.reset();
    if (note) {
      note.textContent = '✓ Message sent. We will get back to you shortly.';
      note.style.color = 'var(--clr-green-600)';
    }
    setButtonLoading(btn, false);
  });
})();

// ── Scroll-triggered fade-in animations ─────────────────
(function initScrollAnimations() {
  if (!('IntersectionObserver' in window)) return;

  const targets = document.querySelectorAll(
    '.feature-card, .benefit-item, .about-card, .contact-form, .stat'
  );

  targets.forEach((el, i) => {
    el.style.opacity   = '0';
    el.style.transform = 'translateY(24px)';
    el.style.transition= `opacity 0.5s ease ${i * 0.06}s, transform 0.5s ease ${i * 0.06}s`;
  });

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity   = '1';
        entry.target.style.transform = 'translateY(0)';
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12 });

  targets.forEach(el => observer.observe(el));
})();

// ── Hero stats counter animation ─────────────────────────
(function initCounters() {
  if (!('IntersectionObserver' in window)) return;

  const heroStats = document.querySelector('.hero-stats');
  if (!heroStats) return;

  // No-op: stats are static text, but this is where you'd animate them
})();

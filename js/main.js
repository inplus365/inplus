// INPLUS 공통 스크립트

document.addEventListener('DOMContentLoaded', () => {
  /* 모바일 메뉴 토글 */
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.querySelector('.main-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      nav.classList.toggle('is-open');
      toggle.classList.toggle('is-active');
    });
  }

  /* 폼 탭 전환 (예: 대출신청 / 상담신청) */
  document.querySelectorAll('.form-tabs').forEach((tabGroup) => {
    const tabs = tabGroup.querySelectorAll('.form-tab');
    tabs.forEach((tab) => {
      tab.addEventListener('click', () => {
        tabs.forEach((t) => t.classList.remove('active'));
        tab.classList.add('active');

        const targetId = tab.dataset.target;
        const panelGroup = tab.closest('.form-panel');
        if (!panelGroup) return;
        panelGroup.querySelectorAll('.form-content').forEach((panel) => {
          panel.style.display = panel.id === targetId ? 'block' : 'none';
        });
      });
    });
  });

  /* 폼 제출 UI 시뮬레이션 (실제 전송 없음) */
  document.querySelectorAll('form[data-demo-form]').forEach((form) => {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      const original = btn ? btn.textContent : '';
      if (btn) {
        btn.textContent = '접수되었습니다 ✓';
        btn.disabled = true;
      }
      setTimeout(() => {
        alert('신청이 접수되었습니다. 담당자가 확인 후 순차적으로 연락드리겠습니다.\n(본 사이트는 데모 UI로, 실제 데이터는 전송되지 않습니다.)');
        form.reset();
        if (btn) {
          btn.textContent = original;
          btn.disabled = false;
        }
      }, 400);
    });
  });

  /* 헤더 스크롤 그림자 */
  const header = document.querySelector('.site-header');
  if (header) {
    window.addEventListener('scroll', () => {
      header.style.boxShadow = window.scrollY > 8 ? '0 4px 14px rgba(11,24,48,0.08)' : 'none';
    });
  }
});
